import argparse
import sys
from collections.abc import Callable, Sequence
from dataclasses import replace
from importlib.metadata import version
from pathlib import Path

import anthropic

from llm_wiki_eval.bench import (
    JUDGE_REPORT,
    Baseline,
    BenchResults,
    ComparisonError,
    FaultType,
    InvalidEntriesError,
    JudgeResults,
    LabelsDocument,
    compare_results,
    ragas_baseline,
    read_results,
    spot_check_status,
    unverified_contradictions,
    unverified_labels,
)
from llm_wiki_eval.checks import ArticleSelection, Estimate
from llm_wiki_eval.cli.commands import (
    DEFAULT_BENCH_DIR,
    DEFAULT_JUDGE_DIR,
    DEFAULT_OUTPUT_DIR,
    CheckError,
    JudgeEstimate,
    bench,
    check,
    evaluate,
    judge_labels,
    validate_contradictions,
    validate_labels,
)
from llm_wiki_eval.cli.dashboard import (
    LiveProgress,
    show_bench,
    show_check,
    show_error,
    show_estimate,
    show_evaluation,
    show_judge_results,
    terminal,
)
from llm_wiki_eval.cli.help import Parser
from llm_wiki_eval.cli.providers import (
    DEFAULT_MODEL,
    Models,
    NoCredentialsError,
    ProviderError,
    default_providers,
)
from llm_wiki_eval.cli.wording import (
    FAULT_NAMES,
    HOW_TO_RESUME,
    PrintedProgress,
    counted,
    describe_actual,
    describe_bench_run,
    describe_comparison,
    describe_estimate,
    describe_findings,
    describe_gaps,
    describe_judge_estimate,
    describe_judge_results,
    describe_labels,
    describe_llm_calls,
    describe_usage,
)
from llm_wiki_eval.core import (
    LLM,
    FindingsDocument,
    Providers,
    RetrievalMode,
)
from llm_wiki_eval.judge import JudgeError
from llm_wiki_eval.retrieval import (
    CACHE_DIR_VARIABLE,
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


def _follow(title: str) -> LiveProgress | PrintedProgress:
    """Tells the user on stderr how the run goes."""
    console = terminal(sys.stderr)
    return LiveProgress(console, title) if console else PrintedProgress()


def _print_error(message: str) -> None:
    if console := terminal(sys.stderr):
        show_error(console, message)
    else:
        print(f"error: {message}", file=sys.stderr)


def _print_estimate(description: str) -> None:
    if console := terminal(sys.stdout):
        show_estimate(console, description)
    else:
        print(description, flush=True)


def _print_bench(title: str, results: BenchResults, output_dir: Path) -> None:
    results_file = output_dir / "bench.json"
    console = terminal(sys.stdout)
    if console:
        show_bench(console, title, results, results_file)
    else:
        for run in results.runs:
            print(describe_bench_run(run))
            for line in describe_llm_calls(run):
                print(f"  {line}")
    # The same faults are planted for every run.
    short = [
        FAULT_NAMES[fault_type]
        for fault_type, score in results.runs[0].scores.items()
        if fault_type is not FaultType.BLENDED_CONTRADICTION  # As many as their file holds.
        and score.planted < results.faults_per_type * len(results.seeds)
    ]
    if short:
        print(
            f"note: the Wiki has room for fewer than {results.faults_per_type} of: "
            f"{', '.join(short)}",
            file=sys.stderr,
        )
    if console is None:
        if results.labels:
            print(*describe_labels(results.labels, results.label_counts), sep="\n")
            print(f"  Disagreements are listed in {results_file.with_name(JUDGE_REPORT)}")
        print(f"Results: {results_file}")


def _print_judge_results(title: str, results: JudgeResults, report: Path) -> None:
    if console := terminal(sys.stdout):
        show_judge_results(console, title, results, report)
        return
    scores = [score for score in (results.labels, results.ragtruth) if score]
    for score, lines in zip(scores, describe_judge_results(results), strict=True):
        print(*lines, f"  LLM calls: {describe_usage(score.usage)}", sep="\n")
    print(f"Report: {report}")


def _print_findings(
    title: str, document: FindingsDocument, estimate: Estimate | None, models: Models, report: Path
) -> None:
    """`estimate` is None for a run that judged nothing with an LLM."""
    usage = document.usage
    console = terminal(sys.stdout)
    if usage is not None and estimate is not None:
        if console:
            show_evaluation(console, title, document, usage, estimate, models, report)
            return
        print(describe_actual(usage, document.articles_checked, estimate, models))
        for gap in describe_gaps(document):
            print(gap)
    elif console:
        show_check(console, title, document, report)
        return
    print(describe_findings(len(document.findings), report))


def _add_wiki_location_arguments(
    command: argparse.ArgumentParser, *, wiki_optional: bool = False
) -> None:
    command.add_argument(
        "wiki_root",
        type=Path,
        nargs="?" if wiki_optional else None,
        help="folder holding the raw and wiki folders",
    )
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
    *,
    wiki_optional: bool = False,
) -> None:
    _add_wiki_location_arguments(command, wiki_optional=wiki_optional)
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
        help="Anthropic model ID that judges Claims (default: %(default)s)",
    )
    command.add_argument(
        "--dry-run",
        action="store_true",
        help="show the estimate of Articles, Claims, cost and duration, and make no LLM call",
    )
    command.add_argument(
        "-y", "--yes", action="store_true", help="judge without asking to confirm the estimate"
    )
    command.add_argument(
        "--concurrency",
        type=_positive,
        default=DEFAULT_CONCURRENCY,
        metavar="N",
        help="make up to N LLM calls at once, for Articles and Claims in any order. Raise it if "
        "your Anthropic rate limits allow; the results are the same (default: %(default)s)",
    )


def _add_extraction_argument(command: argparse.ArgumentParser) -> None:
    command.add_argument(
        "--extraction-model",
        metavar="MODEL",
        help="Anthropic model ID that extracts Claims from Articles (default: the --model)",
    )


DEFAULT_CONCURRENCY = 4
"""Within the lowest rate limits of the Anthropic API."""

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


def _seeds(value: str) -> tuple[int, ...]:
    """Argparse reports the ValueError of a part that is not a number."""
    seeds = tuple(int(seed) for seed in value.split(","))
    if len(set(seeds)) < len(seeds):
        raise argparse.ArgumentTypeError(f"each seed only once, not {value}")
    return seeds


def _parser() -> Parser:
    parser = Parser(
        prog="llm-wiki-eval",
        description="Read-only faithfulness evaluator for LLM wikis (Karpathy's pattern).",
    )
    parser.add_argument(
        "--version", action="version", version=f"%(prog)s {version('llm-wiki-eval')}"
    )
    # For the commands that do not take them.
    parser.set_defaults(model=DEFAULT_MODEL, extraction_model=None)
    commands = parser.add_subparsers(dest="command", required=True, metavar="command")
    _add_wiki_arguments(commands.add_parser("check", help="run the free, deterministic checks"))
    eval_command = commands.add_parser(
        "eval", help="judge each Article's Claims against its linked Raw Sources with an LLM"
    )
    _add_wiki_arguments(eval_command)
    _add_judging_arguments(eval_command)
    _add_extraction_argument(eval_command)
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
    _add_extraction_argument(bench_command)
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
        help="Planted Faults of each type but blended contradictions, fewer if the Wiki has no "
        "room (default: %(default)s)",
    )
    bench_command.add_argument(
        "--seed",
        type=_seeds,
        default="0",
        metavar="N[,N...]",
        help="chooses the Planted Faults. Several, such as 1,2,3, plant faults in a copy each and "
        "share one unmodified copy (default: %(default)s)",
    )
    bench_command.add_argument(
        "--labels",
        type=Path,
        metavar="FILE",
        help="labels of the Wiki to compare the judge's Verdict with; refused unless each is "
        "valid and verified by a human, or the file's spot check passed",
    )
    bench_command.add_argument(
        "--contradictions",
        type=Path,
        metavar="FILE",
        help="statements to plant as blended contradictions, all of them, once; refused unless "
        "each is valid and verified by a human",
    )
    compare_command = commands.add_parser(
        "compare",
        help="show whether a change helped: compare two bench.json files with the same Planted "
        "Faults, without an LLM",
    )
    compare_command.add_argument("before", type=Path, help="bench.json from before the change")
    compare_command.add_argument("after", type=Path, help="bench.json from after the change")
    labels_command = commands.add_parser("labels", help="work with Labeled Claims")
    labels_actions = labels_command.add_subparsers(dest="action", required=True, metavar="action")
    validate_command = labels_actions.add_parser(
        "validate", help="check the schema of a labels file and that every quote is verbatim"
    )
    _add_wiki_location_arguments(validate_command)
    validate_command.add_argument("labels_file", type=Path, help="JSON file of Labeled Claims")
    judge_command = labels_actions.add_parser(
        "judge",
        help="measure the judge alone: compare its Verdict with that of each Labeled Claim, or of "
        "each sentence from RAGTruth",
    )
    _add_wiki_arguments(
        judge_command,
        DEFAULT_JUDGE_DIR,
        "judge-results.md and judge-results.json",
        wiki_optional=True,
    )
    judge_command.add_argument(
        "labels_file",
        type=Path,
        nargs="?",
        help="JSON file of labels; refused unless each is valid and verified by a human, or the "
        "file's spot check passed. It and wiki_root can be left out with --ragtruth",
    )
    judge_command.add_argument(
        "--ragtruth",
        type=Path,
        metavar="FILE",
        help="selection of sentences from RAGTruth to compare the judge's Verdict with, such as "
        "ragtruth/selection.json; reported apart from the Labeled Claims",
    )
    judge_command.set_defaults(command_parser=judge_command)
    _add_judging_arguments(judge_command)
    contradictions_command = commands.add_parser(
        "contradictions", help="work with the contradictions `bench` plants"
    )
    contradictions_actions = contradictions_command.add_subparsers(
        dest="action", required=True, metavar="action"
    )
    validate_contradictions_command = contradictions_actions.add_parser(
        "validate",
        help="check the schema of a contradictions file, that every quote is verbatim and that "
        "each statement has a place to go",
    )
    _add_wiki_location_arguments(validate_contradictions_command)
    validate_contradictions_command.add_argument(
        "contradictions_file", type=Path, help="JSON file of contradictions to plant"
    )
    cache_actions = cache_command.add_subparsers(dest="action", required=True, metavar="action")
    cache_actions.add_parser("clear", help="remove the files llm-wiki-eval keeps in the cache")
    return parser


def _providers(make_providers: MakeProviders, models: Models) -> Providers:
    providers = make_providers(models.judge)
    if models.extraction == models.judge:
        return providers
    return replace(providers, extraction_llm=make_providers(models.extraction).llm)


def _clear_cache() -> int:
    cache_dir = default_cache_dir()
    try:
        cleared = clear_cache(cache_dir)
    except (NotACacheError, OSError) as error:
        _print_error(str(error))
        return 2
    print(f"Cleared the cache at {cache_dir}" if cleared else f"No cache at {cache_dir}")
    return 0


def _compare(before_file: Path, after_file: Path) -> int:
    try:
        before, after = read_results(before_file), read_results(after_file)
        comparisons = compare_results(before, after)
    except (ComparisonError, OSError) as error:
        _print_error(str(error))
        return 2

    def models(results: BenchResults) -> Models:
        return Models(results.model, results.extraction_model or results.model)

    print(f"Before: {before_file} ({models(before)})")
    print(f"After:  {after_file} ({models(after)})")
    for comparison in comparisons:
        print(f"\n{describe_comparison(comparison)}")
    return 0


def _validate(file: Path, kind: str, read: Callable[[], tuple[int, int, str | None]]) -> int:
    """Checks a file of entries of this kind with `read`, which returns how many it holds, how
    many of them no human has verified, and a line more to print, if any."""
    try:
        count, waiting, more = read()
    except InvalidEntriesError as error:
        if console := terminal(sys.stderr):
            show_error(console, "\n".join(error.problems), title=f"{file} is not valid")
        else:
            print(f"{file} is not valid:", file=sys.stderr)
            for problem in error.problems:
                print(f"  {problem}", file=sys.stderr)
        return 1
    except (CheckError, OSError) as error:
        _print_error(str(error))
        return 2
    print(f"{counted(count, kind)} valid, {waiting} not verified by a human")
    if more:
        print(more)
    return 0


def _validate_labels(wiki_root: Path, file: Path, layout: Layout) -> int:
    def read() -> tuple[int, int, str | None]:
        document = validate_labels(wiki_root, file, layout=layout)
        return len(document.labels), len(unverified_labels(document)), _spot_check(document)

    return _validate(file, "label", read)


def _spot_check(document: LabelsDocument) -> str | None:
    """What `labels validate` says of the spot check, if the file has one."""
    if document.spot_check is None:
        return None
    status = spot_check_status(document)
    if not status.passed:
        return "spot check not passed: " + "; ".join(status.missing)
    return f"spot check passed: {status.rejected} of {status.sampled} sampled sure labels rejected"


def _validate_contradictions(wiki_root: Path, file: Path, layout: Layout) -> int:
    def read() -> tuple[int, int, str | None]:
        document = validate_contradictions(wiki_root, file, layout=layout)
        return len(document.contradictions), len(unverified_contradictions(document)), None

    return _validate(file, "contradiction", read)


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

    `labels validate` and `contradictions validate` exit 1 when the file is not valid.
    `eval`, `bench` and `labels judge` exit 1 when the estimate is not confirmed, and 0
    after a dry run. A run stopped with Ctrl-C exits 130.
    """
    args = _parser().parse_args(argv)
    if args.command == "cache":
        return _clear_cache()
    if args.command == "compare":
        return _compare(args.before, args.after)

    if args.command == "labels" and args.action == "judge":
        wiki_and_labels = (args.wiki_root, args.labels_file)
        if wiki_and_labels.count(None) == 1 or (None in wiki_and_labels and not args.ragtruth):
            args.command_parser.error(
                "give both wiki_root and labels_file, --ragtruth, or all three"
            )

    layout = Layout(wiki_dir=args.wiki_dir, raw_dir=args.raw_dir)
    if args.command == "labels" and args.action == "validate":
        return _validate_labels(args.wiki_root, args.labels_file, layout)
    if args.command == "contradictions":
        return _validate_contradictions(args.wiki_root, args.contradictions_file, layout)

    name = "labels judge" if args.command == "labels" else args.command
    title = f"{name} {args.wiki_root or args.ragtruth}"
    models = Models(judge=args.model, extraction=args.extraction_model or args.model)
    estimates: list[Estimate] = []
    baseline: Baseline | None = None

    question = f"Judge these {'Claims' if args.command == 'labels' else 'Articles'}? [y/N] "

    confirmed = False

    def confirm(estimate: Estimate) -> bool:
        nonlocal confirmed
        estimates.append(estimate)
        if isinstance(estimate, JudgeEstimate):
            given = {
                "Labeled Claims": estimate.labeled_claims,
                "Agent Labels": estimate.agent_labels,
                "RAGTruth sentences": estimate.ragtruth_sentences,
            }
            _print_estimate(describe_judge_estimate(estimate, models, given))
        else:
            _print_estimate(describe_estimate(estimate, models))
        if baseline:
            print(f"  LLM calls, cost and duration include the {baseline.name} baseline.")
        if args.command == "bench" and args.labels:
            print("  LLM calls, cost and duration include judging the labels.")
        if args.command == "eval" and args.articles is not None and not estimate.articles:
            print(
                f"warning: --articles {args.articles!r} matches no Article that links to a Raw "
                "Source",
                file=sys.stderr,
            )
        if args.dry_run:
            print("Dry run: no LLM call made.")
            return False
        confirmed = not estimate.calls or args.yes or ask(question)
        return confirmed

    try:
        if args.command == "bench":
            providers = _providers(make_providers, models)
            baseline = make_baseline(providers.llm)
            if baseline is None:
                print(
                    "Ragas is not installed, so there is no baseline to compare with. To add it: "
                    "uv sync --extra baselines",
                    file=sys.stderr,
                )
            with _follow(title) as progress:
                results = bench(
                    args.wiki_root,
                    providers=providers,
                    output_dir=args.output,
                    layout=layout,
                    seeds=args.seed,
                    faults_per_type=args.faults_per_type,
                    retrieval=_BENCH_MODES[args.retrieval],
                    labels_file=args.labels,
                    contradictions_file=args.contradictions,
                    baseline=baseline,
                    progress=progress,
                    judging=progress.judging,
                    concurrency=args.concurrency,
                    confirm=confirm,
                )
            if results is None:
                return _not_judged(dry_run=args.dry_run)
            _print_bench(title, results, args.output)
            return 0
        if args.command == "labels":
            with _follow(title) as progress:
                judged = judge_labels(
                    args.wiki_root,
                    args.labels_file,
                    providers=_providers(make_providers, models),
                    ragtruth_file=args.ragtruth,
                    output_dir=args.output,
                    layout=layout,
                    progress=progress,
                    judging=progress.judging,
                    concurrency=args.concurrency,
                    confirm=confirm,
                )
            if judged is None:
                return _not_judged(dry_run=args.dry_run)
            _print_judge_results(title, judged, args.output / JUDGE_REPORT)
            return 0
        document: FindingsDocument | None
        if args.command == "eval":
            with _follow(title) as progress:
                document = evaluate(
                    args.wiki_root,
                    providers=_providers(make_providers, models),
                    output_dir=args.output,
                    layout=layout,
                    progress=progress,
                    retrieval=RetrievalMode.FULL_CONTEXT
                    if args.full_context
                    else RetrievalMode.HYBRID,
                    selection=ArticleSelection(pattern=args.articles, limit=args.max_articles),
                    concurrency=args.concurrency,
                    confirm=confirm,
                )
        else:
            document = check(args.wiki_root, output_dir=args.output, layout=layout)
    except (CheckError, OSError, JudgeError, ProviderError, anthropic.AnthropicError) as error:
        _print_error(str(error))
        if args.command != "check" and not isinstance(
            error, (CheckError, OSError, NoCredentialsError)
        ):
            print(HOW_TO_RESUME, file=sys.stderr)
        return 2
    except KeyboardInterrupt:
        print("Interrupted.", file=sys.stderr)
        if confirmed:
            print(HOW_TO_RESUME, file=sys.stderr)
        return 130
    if document is None:
        return _not_judged(dry_run=args.dry_run)
    _print_findings(
        title,
        document,
        estimates[0] if estimates else None,
        models,
        args.output / "report.md",
    )
    return 0
