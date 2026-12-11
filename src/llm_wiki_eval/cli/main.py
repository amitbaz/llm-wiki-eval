import argparse
import sys
from collections.abc import Callable, Sequence
from pathlib import Path

import anthropic

from llm_wiki_eval.checks import ArticleSelection, Estimate
from llm_wiki_eval.cli.commands import DEFAULT_OUTPUT_DIR, CheckError, check, evaluate
from llm_wiki_eval.cli.providers import (
    DEFAULT_MODEL,
    ProviderError,
    anthropic_providers,
    cost_usd,
    duration_seconds,
)
from llm_wiki_eval.core import ArticleResult, FindingsDocument, Providers, RetrievalMode, RunUsage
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


def _elapsed(seconds: float) -> str:
    minutes, rest = divmod(round(seconds), 60)
    return f"{minutes} min {rest} s" if minutes else f"{rest} s"


def _describe_actual(usage: RunUsage, articles: int, estimate: Estimate, model: str) -> str:
    """The measured values, each beside its estimate."""
    cost = "unknown" if usage.cost_usd is None else f"${usage.cost_usd:,.4f}"
    return "\n".join(
        [
            "Actual:",
            f"  Articles:  {articles} (estimated {estimate.articles})",
            f"  Claims:    {usage.claims} (estimated about {estimate.claims})",
            f"  LLM calls: {usage.llm_calls} (estimated about {len(estimate.calls)}); "
            f"{usage.input_tokens:,} input, {usage.output_tokens:,} output tokens "
            f"(estimated {_tokens(estimate.input_tokens)}, {_tokens(estimate.output_tokens)})",
            f"  Cost:      {cost} (estimated {_cost(estimate, model)})",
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
        ]
    )


def _raw_sources(count: int) -> str:
    return f"{count} Raw Source{'' if count == 1 else 's'}"


class _PrintedProgress:
    """Lines on stderr: a run to resume, indexing, then one per Article as it starts and one when
    it is judged."""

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


def _add_wiki_arguments(command: argparse.ArgumentParser) -> None:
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
    command.add_argument(
        "-o",
        "--output",
        type=Path,
        default=DEFAULT_OUTPUT_DIR,
        help="directory for report.md and findings.json (default: ./%(default)s)",
    )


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
    eval_command.add_argument(
        "--model",
        default=DEFAULT_MODEL,
        help="Anthropic model ID that extracts and judges Claims (default: %(default)s)",
    )
    eval_command.add_argument(
        "--full-context",
        action="store_true",
        help="judge each Claim against the whole text of each linked Raw Source instead of "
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
    eval_command.add_argument(
        "--dry-run",
        action="store_true",
        help="show the estimate of Articles, Claims, cost and duration, and make no LLM call",
    )
    eval_command.add_argument(
        "-y", "--yes", action="store_true", help="judge without asking to confirm the estimate"
    )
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


def main(
    argv: Sequence[str] | None = None,
    *,
    make_providers: MakeProviders = anthropic_providers,
    ask: Ask = _ask,
) -> int:
    """Return the exit status. Findings do not change it: the report is the interface.

    `eval` exits 1 when its estimate is not confirmed, and 0 after a dry run.
    """
    args = _parser().parse_args(argv)
    if args.command == "cache":
        return _clear_cache()

    estimates: list[Estimate] = []

    def confirm(estimate: Estimate) -> bool:
        estimates.append(estimate)
        print(_describe(estimate, args.model), flush=True)
        if args.articles is not None and not estimate.articles:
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
        layout = Layout(wiki_dir=args.wiki_dir, raw_dir=args.raw_dir)
        document: FindingsDocument | None
        if args.command == "eval":
            document = evaluate(
                args.wiki_root,
                providers=make_providers(args.model),
                output_dir=args.output,
                layout=layout,
                progress=_PrintedProgress(),
                retrieval=RetrievalMode.FULL_CONTEXT
                if args.full_context
                else RetrievalMode.KEYWORD,
                selection=ArticleSelection(pattern=args.articles, limit=args.max_articles),
                confirm=confirm,
            )
        else:
            document = check(args.wiki_root, output_dir=args.output, layout=layout)
    except (CheckError, OSError, JudgeError, ProviderError, anthropic.AnthropicError) as error:
        print(f"error: {error}", file=sys.stderr)
        if not isinstance(error, (CheckError, OSError)):
            print(
                "Claims judged so far are saved. Run the same command again to resume.",
                file=sys.stderr,
            )
        return 2
    if document is None:
        if args.dry_run:
            return 0
        print(
            "Not confirmed; nothing was judged. Pass --yes to skip the question.", file=sys.stderr
        )
        return 1
    if document.usage is not None and estimates:
        print(_describe_actual(document.usage, document.articles_checked, estimates[0], args.model))
    count = len(document.findings)
    noun = "finding" if count == 1 else "findings"
    print(f"{count} {noun}. Report: {args.output / 'report.md'}")
    return 0
