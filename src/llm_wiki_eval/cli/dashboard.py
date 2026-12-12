"""What the command line draws in a terminal: the logo and running totals beside the output.

Only for a stream `terminal` gives a console for. Everything else gets the text of `wording`.
"""

import time
from collections import Counter
from collections.abc import Sequence
from dataclasses import dataclass
from os.path import commonpath
from pathlib import Path
from threading import RLock
from types import TracebackType
from typing import Self, TextIO

from rich.align import Align
from rich.console import Console, Group, RenderableType
from rich.live import Live
from rich.panel import Panel
from rich.progress_bar import ProgressBar
from rich.table import Table
from rich.text import Text

from llm_wiki_eval.bench import (
    JUDGE_REPORT,
    BenchResults,
    BenchRun,
    JudgeResults,
)
from llm_wiki_eval.checks import Estimate
from llm_wiki_eval.cli import logo
from llm_wiki_eval.cli.logo import GREEN, ORANGE
from llm_wiki_eval.cli.providers import Models, duration_seconds
from llm_wiki_eval.cli.wording import (
    FAULT_NAMES,
    INTERRUPTED_RUN,
    STOPPING,
    cost_text,
    describe_clean_copy,
    describe_findings,
    describe_judge_results,
    describe_labels,
    describe_llm_calls,
    describe_lost_details,
    describe_misses,
    describe_not_judged,
    describe_unchecked,
    dollars,
    duration_text,
    elapsed,
    fault_counts,
    percent,
    raw_sources_text,
    tokens,
)
from llm_wiki_eval.core import ArticleResult, FindingsDocument, NotJudgedArticle, RunUsage
from llm_wiki_eval.report import finding_title

MAX_WIDTH = 110
_SIDE_WIDTH = 25
_PANEL_EDGES = 4
"""Columns a panel's border and padding take."""
_MAIN_WIDTH = 51
"""What the main panel needs inside; with less, the side panel is dropped. 80 columns are enough."""
_BAR_WIDTH = 10
_GAP = 2
_PATH_WIDTH = 28
"""Most file names fit. The bars are dropped before the paths get less."""

Facts = Sequence[tuple[str, str | Text]]
"""The running totals of the side panel, each with its name."""


def terminal(stream: TextIO) -> Console | None:
    """A console for a stream a person is looking at; None for a pipe, a file or a terminal that
    cannot draw."""
    if not stream.isatty():
        return None
    console = Console(file=stream, highlight=False, markup=False, emoji=False)
    drawable = console.is_terminal and not console.is_dumb_terminal
    return console if drawable and console.encoding.startswith("utf") else None


def shows_logo(console: Console) -> bool:
    """Without colours, the logo is a shapeless block."""
    return console.color_system is not None and not console.no_color


def _width(console: Console) -> int:
    return min(console.width, MAX_WIDTH)


def _has_side(console: Console, needs: int) -> bool:
    return _width(console) - _SIDE_WIDTH - _PANEL_EDGES >= needs


def main_width(console: Console, needs: int = _MAIN_WIDTH) -> int:
    """The columns inside the main panel, when its contents need `needs`."""
    side = _SIDE_WIDTH if _has_side(console, needs) else 0
    return max(1, _width(console) - side - _PANEL_EDGES)


def framed(
    console: Console,
    title: str,
    main: RenderableType,
    *,
    face: Text,
    facts: Facts,
    needs: int = _MAIN_WIDTH,
) -> RenderableType:
    """The main panel, beside the logo and the totals where there is room for both."""
    heading = Text(title, style="bold")
    if not _has_side(console, needs):
        line = Text(" · ", style="dim").join(
            Text.assemble((f"{name} ", "dim"), value) for name, value in facts
        )
        return Panel(
            Group(line, Text(), main),
            title=heading,
            title_align="left",
            border_style=GREEN,
            width=_width(console),
        )
    totals = Table.grid(padding=(0, 1), expand=True)
    totals.add_column(style="dim")
    totals.add_column(justify="right")
    for name, value in facts:
        totals.add_row(name, value)
    grid = Table.grid()
    grid.add_row(
        Panel(
            Group(Align.center(face), Text(), totals) if shows_logo(console) else totals,
            title=Text("llm-wiki-eval", style="bold"),
            border_style=GREEN,
            width=_SIDE_WIDTH,
        ),
        Panel(
            main,
            title=heading,
            title_align="left",
            border_style="dim",
            width=_width(console) - _SIDE_WIDTH,
        ),
    )
    return grid


def _bar(share: float, *, rest: str = ORANGE) -> Text:
    full = round(share * _BAR_WIDTH)
    if share < 1:
        full = min(full, _BAR_WIDTH - 1)
    return Text.assemble(("━" * full, GREEN), ("━" * (_BAR_WIDTH - full), rest))


def _finding_count(count: int) -> Text:
    return Text(str(count), style=f"bold {ORANGE}" if count else "dim")


def _keep_end(path: str, width: int) -> str:
    """Articles of one folder differ at the end of their paths."""
    return path if len(path) <= width else f"…{path[len(path) - width + 1 :]}"


@dataclass(frozen=True)
class _Row:
    path: str
    result: ArticleResult | None = None
    """None while the Article is judged, and for a baseline, which gives no result per Article."""
    findings: int = 0
    not_judged: bool = False
    """Whether a broken LLM answer left the Article without a result."""


_UNKNOWN = Text("?", style="bold")


def _mark(row: _Row, result: ArticleResult) -> Text:
    if row.findings:
        return Text("~", style=f"bold {ORANGE}")
    unknown = (
        result.unjudged_claims or result.unchecked_sentences or result.sentences_with_lost_details
    )
    return _UNKNOWN if unknown else Text("✓", style=f"bold {GREEN}")


_ARTICLE_NUMBERS = ("Score", "Claims", "Findings")


def _article_table(rows: Sequence[_Row], width: int, *, judging: int = 0) -> Table:
    """One line per Article, under the folder they share. `judging` tells how many of the last ones
    are not done."""
    folder = Path(commonpath([Path(row.path).parent for row in rows])).as_posix()
    shared = "" if folder == "." else f"{folder}/"
    numbers = sum(map(len, _ARTICLE_NUMBERS))
    gap = _GAP
    path_width = width - 1 - _BAR_WIDTH - numbers - 5 * gap
    with_bar = path_width >= _PATH_WIDTH
    if not with_bar:
        gap = 1
        path_width = max(8, width - 1 - numbers - 4 * gap)

    table = Table(box=None, header_style="dim", padding=(0, gap, 0, 0), pad_edge=False)
    table.add_column(width=1)
    table.add_column(_keep_end(shared, path_width) or "Article", width=path_width, no_wrap=True)
    if with_bar:
        table.add_column(width=_BAR_WIDTH)
    for name in _ARTICLE_NUMBERS:
        table.add_column(name, justify="right", no_wrap=True)
    for number, row in enumerate(rows, start=1):
        path = _keep_end(row.path.removeprefix(shared), path_width)
        if number > len(rows) - judging:
            waiting = Text("judging", style="dim")
            cells = [Text(">", style="bold"), Text(path, style="bold")]
            table.add_row(*cells, *([waiting] if with_bar else []))
        elif row.not_judged:
            note = Text("not judged", style="dim")
            table.add_row(_UNKNOWN, Text(path), *([note] if with_bar else []))
        elif row.result is None:
            table.add_row(Text("·", style="dim"), path)
        else:
            score = row.result.faithfulness_score
            table.add_row(
                _mark(row, row.result),
                path,
                *([Text() if score is None else _bar(score)] if with_bar else []),
                percent(score),
                str(len(row.result.claims)),
                _finding_count(row.findings),
            )
    return table


_MOST_JUDGING = 4
"""Articles shown as being judged. With many LLM calls at once there can be more than fit."""


class LiveProgress:
    """The dashboard of a run under way. It is drawn from the first indexing or Article on, and is
    gone once the run ends, when the results take its place."""

    def __init__(self, console: Console, title: str) -> None:
        self._console = console
        self._title = title
        self._copy: str | None = None
        self._changing = RLock()
        """Guards what follows, which the threads of the run change and the display reads."""
        self._done: list[_Row] = []
        self._judging: list[str] = []
        """The Articles started and not done."""
        self._total = 0
        self._status = ""
        self._started = time.monotonic()
        self._live: Live | None = None
        self._closed = False
        """Whether the run has ended; a thread it did not wait for may still tell of an Article."""

    def __enter__(self) -> Self:
        return self

    def __exit__(
        self,
        kind: type[BaseException] | None,
        error: BaseException | None,
        trace: TracebackType | None,
    ) -> None:
        with self._changing:
            self._closed = True
        if self._live:
            self._live.stop()

    def interrupted_run_found(self) -> None:
        self._console.print(INTERRUPTED_RUN)

    def judging(self, copy: str) -> None:
        """Told by `bench` which copy is judged next."""
        with self._changing:
            self._copy, self._done, self._judging, self._total = copy, [], [], 0
        self._show("")

    def indexing_started(self, raw_sources: int, cache_dir: Path) -> None:
        self._show(f"Indexing {raw_sources_text(raw_sources)} in {cache_dir}")

    def embedding_started(self, chunks: int) -> None:
        self._show(f"Embedding {chunks} new chunk{'' if chunks == 1 else 's'} on this machine")

    def indexing_done(self, raw_sources: int, indexed: int) -> None:
        self._show(f"Indexed {raw_sources_text(raw_sources)} ({indexed} new or changed)")

    def article_started(self, path: str, number: int, total: int) -> None:
        with self._changing:
            self._judging.append(path)
            self._total = total
        self._show("")

    def article_judged(self, result: ArticleResult, finding_count: int) -> None:
        self._finish(_Row(result.path, result, finding_count))

    def article_not_judged(self, article: NotJudgedArticle) -> None:
        self._finish(_Row(article.path, not_judged=True))

    def article_done(self, path: str) -> None:
        self._finish(_Row(path))

    def stopping(self) -> None:
        self._show(STOPPING)

    def _finish(self, row: _Row) -> None:
        with self._changing:
            self._judging.remove(row.path)
            self._done.append(row)
        self._show("")

    def _show(self, status: str) -> None:
        with self._changing:
            if self._closed:
                return
            self._status = status
            live = self._live
            if live is None:
                self._started = time.monotonic()
                self._live = live = Live(
                    console=self._console,
                    get_renderable=self._draw,
                    refresh_per_second=8,
                    transient=True,
                )
        # Not while holding the lock, which drawing needs too. Starting twice does nothing.
        live.start()
        live.refresh()

    def _draw(self) -> RenderableType:
        with self._changing:
            finished, started = [*self._done], [*self._judging]
        now = time.monotonic()
        done = len(finished)
        width = main_width(self._console)

        # Borders, the column names, the count, the progress, and a line left for the cursor; then
        # the totals, which a narrow terminal shows above the Articles.
        room = max(1, self._console.height - (7 if _has_side(self._console, _MAIN_WIDTH) else 10))
        judging = started[:_MOST_JUDGING]
        room -= (len(started) > len(judging)) + bool(self._status)
        hidden = max(0, len(finished) + len(judging) - max(1, room))
        rows = [*finished[hidden:], *map(_Row, judging)]
        parts: list[RenderableType] = []
        if rows:
            parts.append(_article_table(rows, width, judging=len(judging)))
            if len(started) > len(judging):
                parts.append(Text(f"  {len(started) - len(judging)} more judging", style="dim"))
            if hidden:
                parts.append(Text(f"  {min(hidden, done)} more done", style="dim"))
        if self._status or not rows:
            parts.append(Text(self._status or "Starting", style="dim", overflow="ellipsis"))
        if self._total:
            progress = Table.grid(padding=(0, _GAP))
            progress.add_row(
                ProgressBar(
                    total=self._total,
                    completed=done,
                    width=max(4, min(30, width - 12)),
                    complete_style=GREEN,
                    finished_style=GREEN,
                ),
                f"{done}/{self._total}",
            )
            parts.append(progress)

        results = [row for row in finished if row.result]
        facts: Facts = [
            ("Articles", f"{done}/{self._total}" if self._total else "0"),
            ("Claims", str(sum(len(row.result.claims) for row in results if row.result))),
            ("Findings", _finding_count(sum(row.findings for row in results))),
            ("Elapsed", elapsed(now - self._started)),
        ]
        return framed(
            self._console,
            self._copy or self._title,
            Group(*parts),
            face=logo.draw("reading", look=-1 if now % 3 < 1.5 else 1, blink=now % 4 > 3.8),
            facts=facts,
        )


def _print_line(console: Console, line: str) -> None:
    """Below the panels, where a long path is not cut and can be copied whole."""
    console.print(Text(line), soft_wrap=True)


def _verdict(findings: int) -> Text:
    return logo.draw("unsupported" if findings else "supported")


def show_estimate(console: Console, description: str) -> None:
    """`description` is as `wording` gives it: a heading with a note in brackets, then lines."""
    heading, *lines = description.splitlines()
    title, _, note = heading.removesuffix("):").partition(" (")
    console.print(
        Panel(
            Text("\n".join([*(line.removeprefix("  ") for line in lines), f"{note}."])),
            title=Text(title, style="bold"),
            title_align="left",
            border_style=GREEN,
            width=_width(console),
        )
    )


def show_check(console: Console, title: str, document: FindingsDocument, report: Path) -> None:
    count = len(document.findings)
    kinds = Table.grid(padding=(0, _GAP))
    for kind, number in Counter(map(finding_title, document.findings)).most_common():
        kinds.add_row(kind, _finding_count(number))
    console.print(
        framed(
            console,
            title,
            kinds if count else Text("Nothing to fix."),
            face=_verdict(count),
            facts=[
                ("Articles", str(document.articles_checked)),
                ("Findings", _finding_count(count)),
            ],
        )
    )
    _print_line(console, describe_findings(count, report))


def show_evaluation(
    console: Console,
    title: str,
    document: FindingsDocument,
    usage: RunUsage,
    estimate: Estimate,
    models: Models,
    report: Path,
) -> None:
    """The Articles, lowest score first, then what the run took beside its estimate."""
    count = len(document.findings)
    per_article = Counter(finding.location.path for finding in document.findings)
    rows = sorted(
        (_Row(article.path, article, per_article[article.path]) for article in document.articles),
        key=lambda row: (
            1.0
            if row.result is None or row.result.faithfulness_score is None
            else row.result.faithfulness_score,
            -row.findings,
        ),
    )
    room = max(5, console.height - 18)
    parts: list[RenderableType] = []
    if rows:
        parts.append(_article_table(rows[:room], main_width(console)))
        if len(rows) > room:
            parts.append(Text(f"  {len(rows) - room} more in the report", style="dim"))
        parts.append(Text())

    took = Table(box=None, header_style="dim", padding=(0, _GAP, 0, 0), pad_edge=False)
    took.add_column(style="dim")
    took.add_column("Actual", justify="right")
    took.add_column("Estimated")
    for row in (
        ("Articles", str(document.articles_checked), str(estimate.articles)),
        ("Claims", str(usage.claims), f"about {estimate.claims}"),
        ("LLM calls", str(usage.llm_calls), f"about {len(estimate.calls)}"),
        ("Input tokens", f"{usage.input_tokens:,}", tokens(estimate.input_tokens)),
        ("From the cache", f"{usage.cache_read_tokens:,}", tokens(estimate.cache_read_tokens)),
        ("Output tokens", f"{usage.output_tokens:,}", tokens(estimate.output_tokens)),
        ("Cost", dollars(usage.cost_usd), cost_text(estimate, models)),
        (
            "Duration",
            elapsed(usage.duration_seconds),
            duration_text(duration_seconds(estimate)),
        ),
    ):
        took.add_row(*row)
    parts.append(took)
    console.print(
        framed(
            console,
            title,
            Group(*parts),
            face=_verdict(count),
            facts=[
                ("Articles", str(document.articles_checked)),
                ("Claims", str(usage.claims)),
                ("Findings", _finding_count(count)),
                ("Cost", dollars(usage.cost_usd)),
            ],
        )
    )
    if not_judged := describe_not_judged(document):
        _print_line(console, not_judged)
    if unchecked := describe_unchecked(document):
        _print_line(console, unchecked)
    if lost := describe_lost_details(document):
        _print_line(console, lost)
    _print_line(console, describe_findings(count, report))


_FAULT_COLUMNS = ("Planted", "Caught", "Recall", "Precision")
_FAULT_WIDTH = max(map(len, FAULT_NAMES.values()))
_BENCH_WIDTH = _FAULT_WIDTH + sum(len(name) + 1 for name in _FAULT_COLUMNS)
_BASELINE_WIDTH = len("Recall") + len("Precision") + 2


def _fault_table(run: BenchRun, *, with_bar: bool) -> Table:
    baseline = run.baseline
    table = Table(box=None, header_style="dim", padding=(0, 1, 0, 0), pad_edge=False)
    table.add_column("Planted Fault", vertical="bottom", no_wrap=True)
    for name in _FAULT_COLUMNS:
        table.add_column(name, justify="right", vertical="bottom", no_wrap=True)
        if name == "Recall" and with_bar:
            table.add_column(width=_BAR_WIDTH)
    if baseline:
        table.add_column(f"{baseline.name}\nrecall", justify="right", min_width=len("Recall"))
        table.add_column(f"{baseline.name}\nprecision", justify="right", no_wrap=True)
    for fault_type, score in run.scores.items():
        cells: list[str | Text] = [
            FAULT_NAMES[fault_type],
            *fault_counts(score),
            percent(score.recall),
        ]
        if with_bar:
            cells.append(Text() if score.recall is None else _bar(score.recall, rest="dim"))
        cells.append(percent(score.precision))
        if baseline:
            other = baseline.scores.get(fault_type)
            cells += [
                percent(other.recall if other else None),
                percent(other.precision if other else None),
            ]
        table.add_row(*cells)
    return table


def show_bench(console: Console, title: str, results: BenchResults, results_file: Path) -> None:
    needs = _BENCH_WIDTH + (_BASELINE_WIDTH if any(run.baseline for run in results.runs) else 0)
    with_bar = main_width(console, needs) >= needs + _BAR_WIDTH + 1
    parts: list[RenderableType] = []
    for number, run in enumerate(results.runs):
        parts += [
            *([Text()] if number else []),
            Text(f"Retrieval: {run.retrieval.value.replace('_', ' ')}", style="bold"),
            _fault_table(run, with_bar=with_bar),
            Text(),
            *(
                Text(line)
                for line in (
                    *describe_misses(run),
                    *describe_clean_copy(run),
                    *describe_llm_calls(run),
                )
            ),
        ]
    if results.labels:
        parts += [Text(), *map(Text, describe_labels(results.labels))]
    console.print(
        framed(
            console,
            title,
            Group(*parts),
            face=logo.draw("supported"),
            facts=[
                ("Runs", str(len(results.runs))),
                ("Faults per type", str(results.faults_per_type)),
                ("Seed", str(results.seeds[0]))
                if len(results.seeds) == 1
                else ("Seeds", str(len(results.seeds))),
            ],
            needs=needs,
        )
    )
    if results.labels:
        report = results_file.with_name(JUDGE_REPORT)
        _print_line(console, f"Disagreements with the labels: {report}")
    _print_line(console, f"Results: {results_file}")


def show_judge_results(console: Console, title: str, results: JudgeResults, report: Path) -> None:
    scores = [score for score in (results.labels, results.ragtruth) if score]
    costs = [score.usage.cost_usd for score in scores]
    known = [cost for cost in costs if cost is not None]
    lines: list[str] = []
    for number, described in enumerate(describe_judge_results(results)):
        lines += [*([""] if number else []), *described]
    console.print(
        framed(
            console,
            title,
            Group(*map(Text, lines)),
            face=_verdict(sum(len(score.disagreements) for score in scores)),
            facts=[
                ("Claims", str(sum(score.claims for score in scores))),
                ("LLM calls", str(sum(score.usage.llm_calls for score in scores))),
                ("Cost", dollars(sum(known) if len(known) == len(costs) else None)),
            ],
        )
    )
    _print_line(console, f"Report: {report}")


def show_error(console: Console, message: str, *, title: str = "error") -> None:
    console.print(
        Panel(
            Text(message),
            title=Text(title, style="bold"),
            title_align="left",
            border_style="red",
            width=_width(console),
        )
    )
