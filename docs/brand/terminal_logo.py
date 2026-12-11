"""The logo drawn with half-block characters for a 24-bit colour terminal.

Not used by the CLI yet. Preview it with `python3 docs/brand/terminal_logo.py`.
"""

import sys
import time
from typing import Literal

State = Literal["reading", "supported", "unsupported"]

GREEN = (23, 134, 107)
CREAM = (255, 241, 207)
ORANGE = (255, 107, 61)
COLOURS = {"G": GREEN, "C": CREAM, "O": ORANGE, ".": None}

PAGE = (
    "..GGGGGGGGGG..",
    ".GGGGGGCCCCCG.",
    *("GGGGGGGCCCCCCG",) * 9,
    "GGGGGGGGGGGGGG",
)
SPLIT = 7  # first column of the Article half
CHECK = ((9, 6), (10, 6), (3, 7), (4, 7), (8, 7), (9, 7), (4, 8), (5, 8), (7, 8), (8, 8))
CHECK_TIP = ((5, 9), (6, 9), (7, 9))
SQUIGGLE = ((7, 8), (8, 7), (9, 8), (10, 7), (11, 8))


def draw(state: State, look: int = 0, blink: bool = False) -> list[str]:
    """Return the six lines of the logo. `look` is -1 for the source side, 1 for the copy side."""
    pixels = [list(row) for row in PAGE]

    def mark(x: int, y: int) -> None:
        pixels[y][x] = "C" if x < SPLIT else "G"

    for y in (4,) if blink else (3, 4):
        for x in (3, 4, 9, 10):
            mark(x + look, y)
    if state == "supported":
        for x, y in CHECK + CHECK_TIP:
            mark(x, y)
    elif state == "unsupported":
        for x in range(2, 6):
            mark(x, 8)
        for x, y in SQUIGGLE:
            pixels[y][x] = "O"
    else:
        for x in range(5, 9):
            mark(x, 8)
    return [
        "".join(_cell(COLOURS[top], COLOURS[bottom]) for top, bottom in zip(*pair, strict=True))
        for pair in zip(pixels[::2], pixels[1::2], strict=True)
    ]


def _cell(top: tuple[int, int, int] | None, bottom: tuple[int, int, int] | None) -> str:
    if top is None:
        if bottom is None:
            return " "
        return "\033[38;2;{};{};{}m▄\033[0m".format(*bottom)
    if bottom is None:
        return "\033[38;2;{};{};{}m▀\033[0m".format(*top)
    return "\033[38;2;{};{};{};48;2;{};{};{}m▀\033[0m".format(*top, *bottom)


def main() -> None:
    glances = [(-1, False), (-1, False), (1, False), (1, False), (0, True), (0, False)]
    results: tuple[State, ...] = ("supported", "unsupported")
    for result in results:
        if sys.stdout.isatty():
            for look, blink in glances:
                print("\n".join(draw("reading", look, blink)))
                time.sleep(0.35)
                print("\033[6A\033[J", end="")
        print("\n".join(draw(result)) + f"\n{result}\n")


if __name__ == "__main__":
    main()
