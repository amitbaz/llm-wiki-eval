"""What the CLI draws in a terminal, and that everything else still gets plain text."""

import io
import json
import re
from collections.abc import Callable
from pathlib import Path

import pytest
from conftest import RAW, MakeWiki
from fakes import NOT_FOUND, FakeBaseline, FakeLLM, providers_with

from llm_wiki_eval.cli import main
from llm_wiki_eval.core import NotJudgedReason

LINKED = "# {title}\n\n> Raw: [w](../raw/here.md)\n\nWidgets are blue.\n"
BLUE: tuple[str, str] = ("Widgets are blue.", "Widgets are blue.")
BIG: tuple[str, str] = ("Widgets are big.", "Widgets are blue.")
LOGO = "▀▀▀▀▀▀"
ORANGE = "255;107;61"


class Terminal(io.StringIO):
    """Stands for a stream a person is looking at."""

    def isatty(self) -> bool:
        return True

    @property
    def text(self) -> str:
        """What was written, without colours and cursor movements."""
        return re.sub(r"\x1b\[[0-9;?]*[a-zA-Z]", "", self.getvalue()).replace("\r", "")


class Screen:
    def __init__(self, out: io.StringIO, err: io.StringIO) -> None:
        self.out, self.err = out, err

    @property
    def shown(self) -> str:
        assert isinstance(self.out, Terminal)
        return self.out.text

    @property
    def shown_err(self) -> str:
        assert isinstance(self.err, Terminal)
        return self.err.text


OpenScreen = Callable[..., Screen]


@pytest.fixture
def screen(monkeypatch: pytest.MonkeyPatch) -> OpenScreen:
    for variable in ("NO_COLOR", "FORCE_COLOR", "TTY_COMPATIBLE"):
        monkeypatch.delenv(variable, raising=False)
    monkeypatch.setenv("TERM", "xterm-256color")
    monkeypatch.setenv("COLORTERM", "truecolor")

    def open_screen(
        width: int = 100, height: int = 40, *, out: bool = True, err: bool = True
    ) -> Screen:
        monkeypatch.setenv("COLUMNS", str(width))
        monkeypatch.setenv("LINES", str(height))
        opened = Screen(Terminal() if out else io.StringIO(), Terminal() if err else io.StringIO())
        monkeypatch.setattr("sys.stdout", opened.out)
        monkeypatch.setattr("sys.stderr", opened.err)
        return opened

    return open_screen


def widest(text: str) -> int:
    """Of the panels; the line with the path of the report is as long as the path."""
    return max(len(line) for line in text.splitlines() if line[:1] in "╭│╰")


def linked_wiki(make_wiki: MakeWiki, *names: str) -> Path:
    articles = {f"wiki/{name}.md": LINKED.format(title=name) for name in names}
    return make_wiki({**articles, "raw/here.md": RAW})


def half_supported(name: str = "fake-llm") -> FakeLLM:
    """Finds two Claims in the Article `beta`, one of them Unsupported, and one in `alpha`."""
    return FakeLLM(
        name=name,
        claims={"# alpha": [BLUE], "# beta": [BLUE, BIG]},
        verdicts={("Widgets are big.", "Widgets are blue."): (NOT_FOUND, "Size not covered.")},
    )


def run_eval(wiki: Path, out: Path, llm: FakeLLM, *options: str) -> int:
    return main(
        ["eval", str(wiki), "-o", str(out), "--yes", *options],
        make_providers=lambda _: providers_with(llm),
    )


# --- Plain text wherever nobody is looking -------------------------------------------------------


def test_piped_output_is_plain_text(
    make_wiki: MakeWiki, tmp_path: Path, screen: OpenScreen
) -> None:
    piped = screen(out=False, err=False)
    out = tmp_path / "out"

    main(["check", str(linked_wiki(make_wiki, "alpha")), "-o", str(out)])

    assert piped.out.getvalue() == f"0 findings. Report: {out / 'report.md'}\n"
    assert piped.err.getvalue() == ""


def test_results_stay_plain_when_only_stderr_is_a_terminal(
    make_wiki: MakeWiki, tmp_path: Path, screen: OpenScreen
) -> None:
    piped = screen(out=False)

    run_eval(linked_wiki(make_wiki, "alpha", "beta"), tmp_path / "out", half_supported())

    assert "\x1b" not in piped.out.getvalue()
    assert "  Claims:    3 (estimated about " in piped.out.getvalue()
    assert LOGO in piped.shown_err


def test_progress_stays_plain_when_only_stdout_is_a_terminal(
    make_wiki: MakeWiki, tmp_path: Path, screen: OpenScreen
) -> None:
    redirected = screen(err=False)

    run_eval(linked_wiki(make_wiki, "alpha", "beta"), tmp_path / "out", half_supported())

    assert "\x1b" not in redirected.err.getvalue()
    assert "[2/2] wiki/beta.md" in redirected.err.getvalue()
    assert LOGO in redirected.shown


def test_a_terminal_that_cannot_draw_gets_plain_text(
    make_wiki: MakeWiki, tmp_path: Path, screen: OpenScreen, monkeypatch: pytest.MonkeyPatch
) -> None:
    dumb = screen()
    monkeypatch.setenv("TERM", "dumb")
    out = tmp_path / "out"

    main(["check", str(linked_wiki(make_wiki, "alpha")), "-o", str(out)])

    assert dumb.out.getvalue() == f"0 findings. Report: {out / 'report.md'}\n"


# --- The dashboard -------------------------------------------------------------------------------


def test_check_counts_each_kind_of_finding(
    make_wiki: MakeWiki, tmp_path: Path, screen: OpenScreen
) -> None:
    terminal = screen()
    wiki = make_wiki({"wiki/a.md": "# A\n", "wiki/b.md": "# B\n", "raw/here.md": RAW})

    main(["check", str(wiki), "-o", str(tmp_path / "out")])

    assert LOGO in terminal.shown
    assert re.search(r"Structural Defect: no Raw Link +2", terminal.shown)
    assert re.search(r"Structural Defect: unreferenced Raw Source +1", terminal.shown)
    assert "3 findings" in terminal.shown
    assert str(tmp_path / "out" / "report.md") in terminal.shown  # whole, however long


def test_eval_shows_each_article_and_the_actual_values_beside_the_estimate(
    make_wiki: MakeWiki, tmp_path: Path, screen: OpenScreen
) -> None:
    terminal = screen()

    status = run_eval(
        linked_wiki(make_wiki, "alpha", "beta"),
        tmp_path / "out",
        half_supported("claude-haiku-5-5"),
    )

    result = terminal.shown.split("Actual")[1]
    before = terminal.shown.split("Actual")[0]
    assert status == 0
    assert re.search(r"~ +beta\.md .*50% +2 +1 ", before)
    assert re.search(r"✓ +alpha\.md .*100% +1 +0 ", before)
    assert re.search(r"Articles +2 +2 ", result)
    assert re.search(r"Claims +3 +about 4 ", result)
    assert re.search(r"LLM calls +\d+ +about \d+ ", result)
    assert re.search(r"Input tokens +[\d,]+ +\d", result)
    assert re.search(r"Output tokens +[\d,]+ +\d", result)
    assert re.search(r"Cost +\$0\.\d{4} +under \$0\.01", result)
    assert re.search(r"Duration +\d+ s +under a minute", result)
    assert "1 finding." in result


def test_eval_follows_the_run_on_stderr(
    make_wiki: MakeWiki, tmp_path: Path, screen: OpenScreen
) -> None:
    terminal = screen()

    run_eval(linked_wiki(make_wiki, "alpha", "beta"), tmp_path / "out", half_supported())

    assert LOGO in terminal.shown_err
    assert "Indexing 1 Raw Source" in terminal.shown_err
    assert "judging" in terminal.shown_err
    assert "2/2" in terminal.shown_err


def test_eval_asks_before_the_live_dashboard_starts(
    make_wiki: MakeWiki, tmp_path: Path, screen: OpenScreen
) -> None:
    terminal = screen()
    seen: list[tuple[str, str]] = []

    def decline(_: str) -> bool:
        seen.append((terminal.shown, terminal.shown_err))
        return False

    status = main(
        ["eval", str(linked_wiki(make_wiki, "alpha")), "-o", str(tmp_path / "out")],
        make_providers=lambda _: providers_with(FakeLLM()),
        ask=decline,
    )

    [(shown, shown_err)] = seen
    assert status == 1
    assert "Estimate for fake-llm" not in shown  # the model asked for, not the LLM's own name
    assert "Estimate for claude-haiku-5-5" in shown
    assert "Claims guessed from sentences, before extraction" in shown
    assert "about 2" in shown
    assert shown_err == ""
    assert "Not confirmed" in terminal.shown_err


def test_orange_marks_only_unsupported_results(
    make_wiki: MakeWiki, tmp_path: Path, screen: OpenScreen
) -> None:
    wiki = linked_wiki(make_wiki, "alpha", "beta")

    clean = screen()
    run_eval(wiki, tmp_path / "clean", FakeLLM(claims={"# alpha": [BLUE]}))
    faulty = screen()
    run_eval(wiki, tmp_path / "faulty", half_supported())

    assert ORANGE not in clean.out.getvalue() + clean.err.getvalue()
    assert ORANGE in faulty.out.getvalue()


def test_an_article_path_is_not_read_as_markup(
    make_wiki: MakeWiki, tmp_path: Path, screen: OpenScreen
) -> None:
    terminal = screen()

    run_eval(linked_wiki(make_wiki, "[red]alpha"), tmp_path / "out", FakeLLM())

    assert " [red]alpha.md" in terminal.shown


def test_articles_that_do_not_fit_are_counted(
    make_wiki: MakeWiki, tmp_path: Path, screen: OpenScreen
) -> None:
    terminal = screen(width=80, height=24)
    names = [f"a{number:02}" for number in range(30)]
    llm = FakeLLM(
        claims={f"# {name}": [BIG if name == "a29" else BLUE] for name in names},
        verdicts={("Widgets are big.", "Widgets are blue."): (NOT_FOUND, "Size not covered.")},
    )

    run_eval(linked_wiki(make_wiki, *names), tmp_path / "out", llm)

    frames = re.split(r"╭[^\n]*llm-wiki-eval", terminal.shown_err)[1:]
    assert max(frame.count("\n") for frame in frames) < 24
    assert re.search(r"\d+ more done", terminal.shown_err)
    results = terminal.shown.split("Findings")[1]
    assert "a29.md" in results.splitlines()[1]  # the lowest score comes first
    shown = len(re.findall(r"a\d\d\.md", results))
    assert f"{30 - shown} more" in results


def test_articles_judged_at_once_fit_and_each_is_shown_done(
    make_wiki: MakeWiki, tmp_path: Path, screen: OpenScreen
) -> None:
    terminal = screen(width=100, height=24)
    names = [f"a{number:02}" for number in range(30)]
    llm = FakeLLM(claims={f"# {name}": [BLUE] for name in names}, pause=0.02)

    run_eval(linked_wiki(make_wiki, *names), tmp_path / "out", llm, "--concurrency", "16")

    frames = re.split(r"╭[^\n]*llm-wiki-eval", terminal.shown_err)[1:]
    assert max(frame.count("\n") for frame in frames) < 24
    assert re.search(r"\d+ more judging", terminal.shown_err)
    assert max(frame.count(" judging ") for frame in frames) > 1
    assert "30/30" in frames[-1]
    assert "judging" not in frames[-1]


def test_articles_with_similar_names_can_be_told_apart_at_80_columns(
    make_wiki: MakeWiki, tmp_path: Path, screen: OpenScreen
) -> None:
    terminal = screen(width=80)
    names = ["accessing-survey-results", "storing-survey-results"]
    articles = {
        f"wiki/surveyjs/{name}.md": f"# {name}\n\n> Raw: [w](../../raw/here.md)\n" for name in names
    }

    run_eval(make_wiki({**articles, "raw/here.md": RAW}), tmp_path / "out", FakeLLM())

    assert "wiki/surveyjs/" in terminal.shown  # the folder they share, once
    assert "cessing-survey-results.md" in terminal.shown
    assert " storing-survey-results.md" in terminal.shown


@pytest.mark.parametrize("width", [40, 60, 79])
def test_a_narrow_terminal_drops_the_side_panel(
    make_wiki: MakeWiki, tmp_path: Path, screen: OpenScreen, width: int
) -> None:
    terminal = screen(width=width)

    run_eval(linked_wiki(make_wiki, "alpha", "beta"), tmp_path / "out", half_supported())

    assert LOGO not in terminal.shown + terminal.shown_err
    assert "beta.md" in terminal.shown
    assert "Claims 3" in re.sub(r" +", " ", terminal.shown)
    assert widest(terminal.shown) <= width


def test_no_color_hides_the_logo(
    make_wiki: MakeWiki, tmp_path: Path, screen: OpenScreen, monkeypatch: pytest.MonkeyPatch
) -> None:
    terminal = screen()
    monkeypatch.setenv("NO_COLOR", "1")

    run_eval(linked_wiki(make_wiki, "alpha", "beta"), tmp_path / "out", half_supported())

    written = terminal.out.getvalue() + terminal.err.getvalue()
    assert "▀" not in written
    assert "\x1b[38;" not in written
    assert "Findings" in terminal.shown


@pytest.mark.parametrize("width", [80, 100, 120])
def test_bench_shows_every_score_without_wrapping(
    make_wiki: MakeWiki, tmp_path: Path, screen: OpenScreen, width: int
) -> None:
    terminal = screen(width=width)
    wiki = linked_wiki(make_wiki, "alpha", "beta")

    status = main(
        [*["bench", str(wiki), "-o", str(tmp_path / "out"), "--yes"], "--faults-per-type", "1"],
        make_providers=lambda _: providers_with(FakeLLM()),
        make_baseline=lambda _: FakeBaseline(),
    )

    assert status == 0
    assert re.search(r"Planted Fault +Planted +Caught +Recall +Precision", terminal.shown)
    assert re.search(r"invented claim +1 +0 +0%.* n/a +0% +n/a", terminal.shown)
    assert "Unmodified copy: 0 of 0 Claims flagged" in terminal.shown
    assert "Unmodified copy, Fake: 0 of 2 sentences flagged (0%)" in terminal.shown
    assert "LLM calls, Fake: 0" in terminal.shown
    assert str(tmp_path / "out" / "bench.json") in terminal.shown
    assert "corrupted copy with Fake, hybrid" in terminal.shown_err
    assert widest(terminal.shown) <= width
    assert (LOGO in terminal.shown) == (width >= 100)


@pytest.mark.parametrize("width", [60, 80, 120])
def test_labels_judge_shows_its_estimate_and_scores_without_wrapping(
    make_wiki: MakeWiki, tmp_path: Path, screen: OpenScreen, width: int
) -> None:
    terminal = screen(width=width)
    wiki = linked_wiki(make_wiki, "alpha")
    label = {
        **{"claim": BLUE[0], "article": "wiki/alpha.md", "article_quote": BLUE[1]},
        **{"comparative": False, "verdict": "supported", "reason": "Stated outright."},
        "evidence": [{"raw_source": "raw/here.md", "quote": "Widgets are blue."}],
        "proposed_by": {"model": "some-model-1", "agent": "codex"},
        "verified_by": "human",
    }
    labels = tmp_path / "labels.json"
    labels.write_text(json.dumps({"schema_version": 1, "labels": [label]}), encoding="utf-8")

    status = main(
        ["labels", "judge", str(wiki), str(labels), "-o", str(tmp_path / "out"), "--yes"],
        make_providers=lambda _: providers_with(FakeLLM()),
    )

    assert status == 0
    assert "Estimate for claude-haiku-5-5" in terminal.shown
    assert "Labeled Claims: 1" in terminal.shown
    assert "Supported Claims passed: 1 of 1 (100%)" in terminal.shown
    assert str(tmp_path / "out" / "judge-results.md") in terminal.shown
    assert "Labeled Claims" in terminal.shown_err


# --- Errors and help -----------------------------------------------------------------------------


def test_an_error_is_boxed_on_stderr_without_the_logo(tmp_path: Path, screen: OpenScreen) -> None:
    terminal = screen(width=200)

    status = main(["check", str(tmp_path / "nowhere"), "-o", str(tmp_path / "out")])

    assert status == 2
    assert re.match(r"╭─ error ─+╮\n│ no wiki/ directory under ", terminal.shown_err)
    assert LOGO not in terminal.shown_err
    assert terminal.shown == ""


def test_an_error_during_the_run_closes_the_dashboard_first(
    make_wiki: MakeWiki, tmp_path: Path, screen: OpenScreen
) -> None:
    terminal = screen()
    llm = FakeLLM(fail_after=0, error=OSError("the disk is full"))

    status = run_eval(linked_wiki(make_wiki, "alpha"), tmp_path / "out", llm)

    assert status == 2
    written = terminal.err.getvalue()
    assert written.index("\x1b[?25h") < written.index("the disk is full")  # the cursor is back


def test_a_wrong_option_is_boxed(screen: OpenScreen) -> None:
    terminal = screen()

    with pytest.raises(SystemExit) as stopped:
        main(["check", "wiki", "--colour"])

    assert stopped.value.code == 2
    assert "usage: llm-wiki-eval" in terminal.shown_err
    assert re.search(r"│ unrecognized arguments: --colour", terminal.shown_err)


@pytest.mark.parametrize("width", [45, 67, 100, 200])
def test_help_is_under_the_logo_without_boxes(screen: OpenScreen, width: int) -> None:
    """A box breaks when the window is made narrower after it is printed; plain lines only wrap."""
    terminal = screen(width=width)

    with pytest.raises(SystemExit) as stopped:
        main(["eval", "--help"])

    lines = terminal.shown.splitlines()
    assert stopped.value.code == 0
    assert LOGO in terminal.shown
    assert "Usage: llm-wiki-eval eval" in terminal.shown
    assert "--max-articles N" in terminal.shown
    assert not set(terminal.shown) & set("╭╮╰╯│─")
    assert max(map(len, lines)) <= min(width, 80)
    assert all(line == line.rstrip() for line in lines)  # spaces at the end would wrap too


def test_piped_help_is_plain(screen: OpenScreen) -> None:
    piped = screen(out=False)

    with pytest.raises(SystemExit):
        main(["eval", "--help"])

    assert piped.out.getvalue().startswith("usage: llm-wiki-eval eval [-h]")
    assert "\x1b" not in piped.out.getvalue()
    assert "╭" not in piped.out.getvalue()


def test_what_a_broken_answer_left_unjudged_gets_no_tick(
    make_wiki: MakeWiki, tmp_path: Path, screen: OpenScreen
) -> None:
    terminal = screen()
    llm = half_supported()
    llm.broken = {
        ("# alpha",): NotJudgedReason.REFUSED_ANSWER,
        ("Widgets are big.", "Collected: "): NotJudgedReason.CUT_OFF_ANSWER,
    }

    run_eval(linked_wiki(make_wiki, "alpha", "beta"), tmp_path / "out", llm)

    assert re.search(r"\? +alpha\.md +not judged", terminal.shown_err)
    assert re.search(r"\? +beta\.md .*100% +1 +0 ", terminal.shown)
    assert "Not judged: 1 Article, 1 Claim. The report says why." in terminal.shown
