import argparse
import sys
from collections.abc import Callable, Sequence
from pathlib import Path

import anthropic

from llm_wiki_eval.bench import (
    Baseline,
    BenchResults,
    BenchRun,
    FaultType,
    InvalidLabelsError,
    ragas_baseline,
    unverified_labels,
)
from llm_wiki_eval.checks import ArticleSelection, Estimate
from llm_wiki_eval.cli.commands import (
    DEFAULT_BENCH_DIR,
    DEFAULT_OUTPUT_DIR,
    CheckError,
    bench,
    check,
    evaluate,
    validate_labels,
)
from llm_wiki_eval.cli.providers import (
    DEFAULT_MODEL,
    ProviderError,
    cost_usd,
    default_providers,
    duration_seconds,
)
from llm_wiki_eval.core import (
    LLM,
    ArticleResult,
    FindingsDocument,
    LLMUsage,
    Providers,
    RetrievalMode,
    RunUsage,
)
from llm_wiki_eval.judge import JudgeError
from llm_wiki_eval.retrieval import (
    CACHE_DIR_VARIABLE,
    TOP_SOURCES,
    NotACacheError,
    clear_cache,
    default_cache_dir,
)
from llm_wiki_eval.wiki import DEFAULT_LAYOUT, Layout

MakeProviders = Callable[[str], Providers]
"""Builds the providers bundle for a model ID."""
MakeBaseline = Callable[[LLM], Baseline | None]
"""Builds the metric `bench` compares with, asking this LLM; None when it is not installed."""
Ask = Callable[[str], bool]
"""Asks the user a yes/no question; True for yes."""


def _ask(question: str) -> bool:
    try:
        answer = input(question)
    except EOFError:
        return False
    return answer.strip().lower() in {"y", "yes"}


def _tokens(count: int) -> str:
    if count >= 1_000_000:
        return f"{count / 1_000_000:.1f}M"
    if count >= 1_000:
        return f"{count / 1_000:.0f}K"
    return str(count)


def _cost(estimate: Estimate, model: str) -> str:
    cost = cost_usd(estimate.calls, model)
    if cost is None:
        return f"unknown: no price on record for {model}"
    return "under $0.01" if cost < 0.01 else f"about ${cost:,.2f}"


def _dollars(cost: float | None) -> str:
    return "unknown" if cost is None else f"${cost:,.4f}"


def _elapsed(seconds: float) -> str:
    minutes, rest = divmod(round(seconds), 60)
    return f"{minutes} min {rest} s" if minutes else f"{rest} s"


def _describe_actual(usage: RunUsage, articles: int, estimate: Estimate, model: str) -> str:
    """The measured values, each beside its estimate."""
    return "\n".join(
        [
            "Actual:",
            f"  Articles:  {articles} (estimated {estimate.articles})",
            f"  Claims:    {usage.claims} (estimated about {estimate.claims})",
            f"  LLM calls: {usage.llm_calls} (estimated about {len(estimate.calls)}); "
            f"{usage.input_tokens:,} input, {usage.output_tokens:,} output tokens "
            f"(estimated {_tokens(estimate.input_tokens)}, {_tokens(estimate.output_tokens)})",
            f"  Cost:      {_dollars(usage.cost_usd)} (estimated {_cost(estimate, model)})",
            f"  Duration:  {_elapsed(usage.duration_seconds)} "
            f"(estimated {_duration(duration_seconds(estimate.calls))})",
        ]
    )


def _duration(seconds: float) -> str:
    if seconds < 60:
        return "under a minute"
    minutes = round(seconds / 60)
    if minutes < 60:
        return f"about {minutes} minute{'' if minutes == 1 else 's'}"
    return f"about {seconds / 3600:.1f} hours"


def _describe(estimate: Estimate, model: str) -> str:
    return "\n".join(
        [
            f"Estimate for {model} (Claims guessed from sentences, before extraction):",
            f"  Articles:  {estimate.articles}",
            f"  Claims:    about {estimate.claims}",
            f"  LLM calls: about {len(estimate.calls)} ({_tokens(estimate.input_tokens)} input, "
            f"{_tokens(estimate.output_tokens)} output tokens)",
            f"  Cost:      {_cost(estimate, model)}",
            f"  Duration:  {_duration(duration_seconds(estimate.calls))}",
            "  Not counted: for each Claim Not Found in its linked Raw Sources, up to "
            f"{1 + TOP_SOURCES} more LLM calls plus one per linked Raw Source.",
        ]
    )


def _raw_sources(count: int) -> str:
    return f"{count} Raw Source{'' if count == 1 else 's'}"


class _PrintedProgress:
    """Lines on stderr: a run to resume, one per Article as it starts and one when it is judged, and
    indexing: before the first Article, or in full-context mode when a search first needs it."""

    def interrupted_run_found(self) -> None:
        print(
            "An interrupted run is saved. Claims it judged are not judged again, so less is left "
            "than the estimate says.",
            file=sys.stderr,
            flush=True,
        )

    def indexing_started(self, raw_sources: int, cache_dir: Path) -> None:
        print(
            f"Indexing {_raw_sources(raw_sources)} in {cache_dir}...", file=sys.stderr, flush=True
        )

    def embedding_started(self, chunks: int) -> None:
        print(
            f"Embedding {chunks} new chunk{'' if chunks == 1 else 's'} on this machine...",
            file=sys.stderr,
            flush=True,
        )

    def indexing_done(self, raw_sources: int, indexed: int) -> None:
        print(
            f"Indexed {_raw_sources(raw_sources)} ({indexed} new or changed)",
            file=sys.stderr,
            flush=True,
        )

    def article_started(self, path: str, number: int, total: int) -> None:
        print(f"[{number}/{total}] {path}", file=sys.stderr, flush=True)

    def article_judged(self, result: ArticleResult, finding_count: int) -> None:
        claims = len(result.claims)
        score = result.faithfulness_score
        print(
            f"      {claims} Claim{'' if claims == 1 else 's'}, "
            f"{finding_count} Finding{'' if finding_count == 1 else 's'}, "
            f"Faithfulness Score {'n/a' if score is None else f'{score:.0%}'}",
            file=sys.stderr,
            flush=True,
        )


_FAULT_NAMES = {
    FaultType.SWAPPED_LITERAL: "swapped literal",
    FaultType.INVENTED_CLAIM: "invented claim",
    FaultType.NEGATED_CLAIM: "negated claim",
    FaultType.REMOVED_DISPUTED_BLOCK: "removed Disputed block",
}


def _percent(ratio: float | None) -> str:
    return "n/a" if ratio is None else f"{ratio:.0%}"


def _describe_bench_run(run: BenchRun) -> str:
    """A table of the scores, then the false alarms on the clean copy."""
    baseline = run.baseline
    rows = [f"  {'Planted Fault':<24}{'planted':>8}{'caught':>8}{'recall':>8}{'precision':>11}"]
    rows += [
        f"  {_FAULT_NAMES[fault_type]:<24}{score.planted:>8}{score.caught:>8}"
        f"{_percent(score.recall):>8}{_percent(score.precision):>11}"
        for fault_type, score in run.scores.items()
    ]
    if baseline:
        recall, precision = f"  {baseline.name} recall", f"  {baseline.name} precision"
        rows[0] += recall + precision
        for number, fault_type in enumerate(run.scores, start=1):
            score = baseline.scores.get(fault_type)
            rows[number] += f"{_percent(score.recall if score else None):>{len(recall)}}"
            rows[number] += f"{_percent(score.precision if score else None):>{len(precision)}}"
    clean = run.clean
    alarms = ", ".join(
        f"{count} {detection.value.replace('_', ' ')}"
        for detection, count in clean.false_alarms.items()
    )
    return "\n".join(
        [
            f"Retrieval: {run.retrieval.value.replace('_', ' ')}",
            *rows,
            f"  Clean copy: {clean.flagged_claims} of {clean.claims} Claims flagged "
            f"({_percent(clean.false_alarm_rate)}); false alarms: {alarms or 'none'}",
            *(
                [
                    f"  Clean copy, {baseline.name}: {baseline.clean.flagged_sentences} of "
                    f"{baseline.clean.sentences} sentences flagged "
                    f"({_percent(baseline.clean.false_alarm_rate)})"
                ]
                if baseline
                else []
            ),
        ]
    )


def _describe_usage(usage: LLMUsage) -> str:
    return (
        f"{usage.llm_calls}; {usage.input_tokens:,} input, {usage.output_tokens:,} output tokens; "
        f"cost {_dollars(usage.cost_usd)}; {_elapsed(usage.duration_seconds)}"
    )


def _print_bench(results: BenchResults, output_dir: Path) -> None:
    for run in results.runs:
        print(_describe_bench_run(run))
        print(f"  LLM calls: {_describe_usage(run.usage)}")
        if run.baseline:
            print(f"  LLM calls, {run.baseline.name}: {_describe_usage(run.baseline.usage)}")
    # The same faults are planted for every run.
    short = [
        _FAULT_NAMES[fault_type]
        for fault_type, score in results.runs[0].scores.items()
        if score.planted < results.faults_per_type
    ]
    if short:
        print(
            f"note: the Wiki has room for fewer than {results.faults_per_type} of: "
            f"{', '.join(short)}",
            file=sys.stderr,
        )
    if results.labels:
        verdicts = ", ".join(
            f"{count} {verdict.value.replace('_', ' ')}"
            for verdict, count in results.labels.verdicts.items()
        )
        print(f"{results.labels.claims} human-verified labels: {verdicts}")
    print(f"Results: {output_dir / 'bench.json'}")


def _add_wiki_location_arguments(command: argparse.ArgumentParser) -> None:
    command.add_argument("wiki_root", type=Path, help="folder holding the raw and wiki folders")
    command.add_argument(
        "--wiki-dir",
        type=Path,
        default=DEFAULT_LAYOUT.wiki_dir,
        help="folder of Articles, relative to wiki_root (default: %(default)s)",
    )
    command.add_argument(
        "--raw-dir",
        type=Path,
        default=DEFAULT_LAYOUT.raw_dir,
        help="folder of Raw Sources, relative to wiki_root (default: %(default)s)",
    )


def _add_wiki_arguments(
    command: argparse.ArgumentParser,
    output: Path = DEFAULT_OUTPUT_DIR,
    outputs: str = "report.md and findings.json",
) -> None:
    _add_wiki_location_arguments(command)
    command.add_argument(
        "-o",
        "--output",
        type=Path,
        default=output,
        help=f"directory for {outputs} (default: ./%(default)s)",
    )


def _add_judging_arguments(command: argparse.ArgumentParser) -> None:
    command.add_argument(
        "--model",
        default=DEFAULT_MODEL,
        help="Anthropic model ID that extracts and judges Claims (default: %(default)s)",
    )
    command.add_argument(
        "--dry-run",
        action="store_true",
        help="show the estimate of Articles, Claims, cost and duration, and make no LLM call",
    )
    command.add_argument(
        "-y", "--yes", action="store_true", help="judge without asking to confirm the estimate"
    )


_BENCH_MODES = {
    "hybrid": (RetrievalMode.HYBRID,),
    "full-context": (RetrievalMode.FULL_CONTEXT,),
    "both": (RetrievalMode.HYBRID, RetrievalMode.FULL_CONTEXT),
}
"""The values of `bench --retrieval`."""


def _positive(value: str) -> int:
    number = int(value)
    if number < 1:
        raise argparse.ArgumentTypeError(f"must be at least 1, not {number}")
    return number


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="llm-wiki-eval",
        description="Read-only faithfulness evaluator for LLM wikis (Karpathy's pattern).",
    )
    commands = parser.add_subparsers(dest="command", required=True, metavar="command")
    _add_wiki_arguments(commands.add_parser("check", help="run the free, deterministic checks"))
    eval_command = commands.add_parser(
        "eval", help="judge each Article's Claims against its linked Raw Sources with an LLM"
    )
    _add_wiki_arguments(eval_command)
    _add_judging_arguments(eval_command)
    eval_command.add_argument(
        "--full-context",
        action="store_true",
        help="judge each Claim against the whole text of each Raw Source instead of "
        "its best-matching passages",
    )
    cache_command = commands.add_parser(
        "cache",
        help=f"manage the cache (in the user cache directory, or ${CACHE_DIR_VARIABLE} if set)",
    )
    eval_command.add_argument(
        "--articles",
        metavar="GLOB",
        help="judge only Articles whose path from wiki_root matches, such as 'wiki/tools/*'",
    )
    eval_command.add_argument(
        "--max-articles",
        type=_positive,
        metavar="N",
        help="judge at most N Articles that link to a Raw Source, in path order",
    )
    bench_command = commands.add_parser(
        "bench", help="measure the evaluator: plant known faults in a copy and score the Findings"
    )
    _add_wiki_arguments(bench_command, DEFAULT_BENCH_DIR, "bench.json and answer-key.json")
    _add_judging_arguments(bench_command)
    bench_command.add_argument(
        "--retrieval",
        choices=list(_BENCH_MODES),
        default="hybrid",
        help="what each Claim is judged against: the best-matching passages, the whole text of "
        "each Raw Source, or one run of each to compare (default: %(default)s)",
    )
    bench_command.add_argument(
        "--faults-per-type",
        type=_positive,
        default=10,
        metavar="N",
        help="Planted Faults of each type, fewer if the Wiki has no room (default: %(default)s)",
    )
    bench_command.add_argument(
        "--seed", type=int, default=0, help="chooses the Planted Faults (default: %(default)s)"
    )
    bench_command.add_argument(
        "--labels",
        type=Path,
        metavar="FILE",
        help="Labeled Claims of the Wiki to count in the results; refused unless each is valid "
        "and verified by a human",
    )
    labels_command = commands.add_parser("labels", help="work with Labeled Claims")
    labels_actions = labels_command.add_subparsers(dest="action", required=True, metavar="action")
    validate_command = labels_actions.add_parser(
        "validate", help="check the schema of a labels file and that every quote is verbatim"
    )
    _add_wiki_location_arguments(validate_command)
    validate_command.add_argument("labels_file", type=Path, help="JSON file of Labeled Claims")
    cache_actions = cache_command.add_subparsers(dest="action", required=True, metavar="action")
    cache_actions.add_parser("clear", help="remove the files llm-wiki-eval keeps in the cache")
    return parser


def _clear_cache() -> int:
    cache_dir = default_cache_dir()
    try:
        cleared = clear_cache(cache_dir)
    except (NotACacheError, OSError) as error:
        print(f"error: {error}", file=sys.stderr)
        return 2
    print(f"Cleared the cache at {cache_dir}" if cleared else f"No cache at {cache_dir}")
    return 0


def _validate_labels(wiki_root: Path, labels_file: Path, layout: Layout) -> int:
    try:
        document = validate_labels(wiki_root, labels_file, layout=layout)
    except InvalidLabelsError as error:
        print(f"{labels_file} is not valid:", file=sys.stderr)
        for problem in error.problems:
            print(f"  {problem}", file=sys.stderr)
        return 1
    except (CheckError, OSError) as error:
        print(f"error: {error}", file=sys.stderr)
        return 2
    count = len(document.labels)
    waiting = len(unverified_labels(document))
    print(f"{count} label{'' if count == 1 else 's'} valid, {waiting} not verified by a human")
    return 0


def _not_judged(*, dry_run: bool) -> int:
    """The exit status of a run that stopped at its estimate."""
    if dry_run:
        return 0
    print("Not confirmed; nothing was judged. Pass --yes to skip the question.", file=sys.stderr)
    return 1


def main(
    argv: Sequence[str] | None = None,
    *,
    make_providers: MakeProviders = default_providers,
    make_baseline: MakeBaseline = ragas_baseline,
    ask: Ask = _ask,
) -> int:
    """Return the exit status. Findings do not change it: the report is the interface.

    `labels validate` exits 1 when the labels are not valid.
    `eval` and `bench` exit 1 when the estimate is not confirmed, and 0 after a dry run.
    """
    args = _parser().parse_args(argv)
    if args.command == "cache":
        return _clear_cache()

    layout = Layout(wiki_dir=args.wiki_dir, raw_dir=args.raw_dir)
    if args.command == "labels":
        return _validate_labels(args.wiki_root, args.labels_file, layout)

    estimates: list[Estimate] = []
    baseline: Baseline | None = None

    def confirm(estimate: Estimate) -> bool:
        estimates.append(estimate)
        print(_describe(estimate, args.model), flush=True)
        if baseline:
            print(f"  LLM calls, cost and duration include the {baseline.name} baseline.")
        if args.command == "eval" and args.articles is not None and not estimate.articles:
            print(
                f"warning: --articles {args.articles!r} matches no Article that links to a Raw "
                "Source",
                file=sys.stderr,
            )
        if args.dry_run:
            print("Dry run: no LLM call made.")
            return False
        return not estimate.calls or args.yes or ask("Judge these Articles? [y/N] ")

    try:
        if args.command == "bench":
            providers = make_providers(args.model)
            baseline = make_baseline(providers.llm)
            if baseline is None:
                print(
                    "Ragas is not installed, so there is no baseline to compare with. To add it: "
                    "uv sync --extra baselines",
                    file=sys.stderr,
                )
            results = bench(
                args.wiki_root,
                providers=providers,
                output_dir=args.output,
                layout=layout,
                seed=args.seed,
                faults_per_type=args.faults_per_type,
                retrieval=_BENCH_MODES[args.retrieval],
                labels_file=args.labels,
                baseline=baseline,
                progress=_PrintedProgress(),
                judging=lambda copy: print(f"Judging the {copy}", file=sys.stderr, flush=True),
                confirm=confirm,
            )
            if results is None:
                return _not_judged(dry_run=args.dry_run)
            _print_bench(results, args.output)
            return 0
        document: FindingsDocument | None
        if args.command == "eval":
            document = evaluate(
                args.wiki_root,
                providers=make_providers(args.model),
                output_dir=args.output,
                layout=layout,
                progress=_PrintedProgress(),
                retrieval=RetrievalMode.FULL_CONTEXT if args.full_context else RetrievalMode.HYBRID,
                selection=ArticleSelection(pattern=args.articles, limit=args.max_articles),
                confirm=confirm,
            )
        else:
            document = check(args.wiki_root, output_dir=args.output, layout=layout)
    except (CheckError, OSError, JudgeError, ProviderError, anthropic.AnthropicError) as error:
        print(f"error: {error}", file=sys.stderr)
        if args.command == "eval" and not isinstance(error, (CheckError, OSError)):
            print(
                "Claims judged so far are saved. Run the same command again to resume.",
                file=sys.stderr,
            )
        return 2
    if document is None:
        return _not_judged(dry_run=args.dry_run)
    if document.usage is not None and estimates:
        print(_describe_actual(document.usage, document.articles_checked, estimates[0], args.model))
    count = len(document.findings)
    noun = "finding" if count == 1 else "findings"
    print(f"{count} {noun}. Report: {args.output / 'report.md'}")
    return 0
