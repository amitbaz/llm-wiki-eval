# pyright: basic, reportMissingImports=false
"""Renders docs/images/eval.gif, the picture of `eval` in the README.

Replays the recorded run in docs/results/sample-report through the CLI's own drawing code, in a
terminal of 100 columns. No LLM is called. Run it again when the dashboard changes (macOS, for its
Menlo font):

    uv run --with pillow --with pyte scripts/render_eval_gif.py
"""

import fcntl
import os
import pty
import re
import select
import struct
import sys
import termios
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
COLUMNS, LINES = 100, 34
CELL_WIDTH, CELL_HEIGHT, FONT_SIZE, MARGIN = 12, 25, 20, 24
BACKGROUND, FOREGROUND, DIM = "#15181D", "#E6E8EB", "#868C96"
NAMED = {"green": "#5FB98F", "red": "#FF5F56", "cyan": "#6CC4DC", "default": FOREGROUND}
FRAME_SECONDS = 0.15
LINE_ARMS = {
    "─": ("left", "right"),
    "│": ("up", "down"),
    "╭": ("right", "down"),
    "╮": ("left", "down"),
    "╰": ("right", "up"),
    "╯": ("left", "up"),
}


def replay() -> None:
    """The run as `eval sample` draws it, with its waits cut short."""
    from llm_wiki_eval.checks import ALL_ARTICLES, estimate
    from llm_wiki_eval.cli.dashboard import (
        LiveProgress,
        show_estimate,
        show_evaluation,
        terminal,
    )
    from llm_wiki_eval.cli.providers import Models
    from llm_wiki_eval.cli.wording import describe_estimate
    from llm_wiki_eval.core import FindingsDocument
    from llm_wiki_eval.retrieval import largest_passage
    from llm_wiki_eval.wiki import load_wiki

    console = terminal(sys.stdout)
    recorded = ROOT / "docs/results/sample-report/findings.json"
    document = FindingsDocument.model_validate_json(recorded.read_text(encoding="utf-8"))
    assert console and document.usage and document.model
    models = Models(document.model, document.extraction_model or document.model)
    expected = estimate(
        load_wiki(ROOT / "sample"), ALL_ARTICLES, lambda raw: largest_passage(raw.text)
    )

    def say(text: str, seconds: float) -> None:
        print(text, end="", flush=True)
        time.sleep(seconds)

    say("$ ", 0.6)
    for letter in "llm-wiki-eval eval sample":
        say(letter, 0.04)
    say("\n", 0.3)
    show_estimate(console, describe_estimate(expected, models))
    say("Judge these Articles? [y/N] ", 1.8)
    say("y\n", 0.4)
    with LiveProgress(console, "eval sample") as progress:
        total = len(document.articles)
        wait = document.usage.duration_seconds / total
        for number, article in enumerate(document.articles, start=1):
            progress.article_started(article.path, number, total)
            for _ in range(8):
                time.sleep(0.15)
                progress._started -= wait / 8  # pyright: ignore[reportPrivateUsage]
            found = [f for f in document.findings if f.location.path == article.path]
            progress.article_judged(article, len(found))
        time.sleep(0.4)
    show_evaluation(
        console,
        "eval sample",
        document,
        document.usage,
        expected,
        models,
        Path("llm-wiki-eval-report/report.md"),
    )
    time.sleep(0.5)


def grey_for_dim(match: re.Match[str]) -> str:
    """pyte ignores the code for dim text, so it is given a colour."""
    codes = match[1].split(";")
    # A 2 after 38 or 48 announces a colour instead.
    if "2" in codes and "38" not in codes and "48" not in codes:
        codes[codes.index("2")] = "38;2;134;140;150"
    return f"\x1b[{';'.join(codes)}m"


def record() -> list:
    """The screen at every `FRAME_SECONDS`, as rows of pyte characters."""
    import pyte

    child, terminal = pty.fork()
    if child == 0:
        size = struct.pack("HHHH", LINES, COLUMNS, 0, 0)
        fcntl.ioctl(1, termios.TIOCSWINSZ, size)
        os.environ.update(TERM="xterm-256color", COLORTERM="truecolor")
        os.environ.pop("NO_COLOR", None)
        replay()
        os._exit(0)
    screen = pyte.Screen(COLUMNS, LINES)
    stream = pyte.Stream(screen)
    frames, pending, ended = [], b"", False
    while not ended:
        time.sleep(FRAME_SECONDS)
        # A repaint is read whole: until nothing more comes for a moment.
        while select.select([terminal], [], [], 0.02)[0]:
            try:
                chunk = os.read(terminal, 65536)
            except OSError:  # Linux; macOS gives nothing at the end.
                chunk = b""
            if not chunk:
                ended = True
                break
            pending += chunk
        # Keep a sequence or character cut in two for the next frame.
        text = pending.decode("utf-8", errors="ignore")
        cut = text.rfind("\x1b")
        if not ended and cut >= 0 and not re.match(r"\x1b\[[0-9;?]*[a-zA-Z]", text[cut:]):
            continue
        pending = b""
        stream.feed(re.sub(r"\x1b\[([0-9;]*)m", grey_for_dim, text))
        frames.append([[screen.buffer[y][x] for x in range(COLUMNS)] for y in range(LINES)])
    os.waitpid(child, 0)
    return frames


def colour(name: str, default: str) -> str:
    if name == "default":
        return default
    return NAMED.get(name) or f"#{name}"


def paint(rows: list, height: int):
    from PIL import Image, ImageDraw, ImageFont

    menlo = "/System/Library/Fonts/Menlo.ttc"
    regular, bold = (ImageFont.truetype(menlo, FONT_SIZE, index=index) for index in (0, 1))
    size = (COLUMNS * CELL_WIDTH + 2 * MARGIN, height * CELL_HEIGHT + 2 * MARGIN)
    image = Image.new("RGB", size, BACKGROUND)
    draw = ImageDraw.Draw(image)
    for y, row in enumerate(rows[:height]):
        for x, cell in enumerate(row):
            left, top = MARGIN + x * CELL_WIDTH, MARGIN + y * CELL_HEIGHT
            right, bottom = left + CELL_WIDTH - 1, top + CELL_HEIGHT - 1
            middle_x, middle_y = left + CELL_WIDTH // 2, top + CELL_HEIGHT // 2
            ink = colour(cell.fg, FOREGROUND)
            if cell.bg != "default":
                draw.rectangle((left, top, right, bottom), fill=colour(cell.bg, BACKGROUND))
            # Blocks and lines are drawn, so that they meet between cells.
            if cell.data == "▀":
                draw.rectangle((left, top, right, middle_y), fill=ink)
            elif cell.data == "▄":
                draw.rectangle((left, middle_y + 1, right, bottom), fill=ink)
            elif cell.data == "━":
                draw.rectangle((left, middle_y - 2, right, middle_y + 2), fill=ink)
            elif cell.data in LINE_ARMS:
                for arm in LINE_ARMS[cell.data]:
                    box = {
                        "left": (left, middle_y, middle_x + 1, middle_y + 1),
                        "right": (middle_x, middle_y, right, middle_y + 1),
                        "up": (middle_x, top, middle_x + 1, middle_y + 1),
                        "down": (middle_x, middle_y, middle_x + 1, bottom),
                    }[arm]
                    draw.rectangle(box, fill=ink)
            elif cell.data.strip():
                draw.text((left, top), cell.data, font=bold if cell.bold else regular, fill=ink)
    return image


def main() -> None:
    from PIL import Image

    frames = record()
    height = max(
        y + 1 for rows in frames for y, row in enumerate(rows) if any(c.data.strip() for c in row)
    )
    images, durations, last = [], [], None
    for rows in frames:
        if rows == last:
            durations[-1] += int(FRAME_SECONDS * 1000)
            continue
        images.append(paint(rows, height))
        durations.append(int(FRAME_SECONDS * 1000))
        last = rows
    durations[-1] = 6000
    palette = images[-1].quantize(64)
    images = [image.quantize(palette=palette, dither=Image.Dither.NONE) for image in images]
    target = ROOT / "docs/images/eval.gif"
    images[0].save(
        target, save_all=True, append_images=images[1:], duration=durations, loop=0, optimize=True
    )
    print(f"{target}: {len(images)} frames, {target.stat().st_size // 1024} KB")


if __name__ == "__main__":
    main()
