import argparse
import sys
from collections.abc import Callable, Sequence
from pathlib import Path

import anthropic

from llm_wiki_eval.cli.commands import DEFAULT_OUTPUT_DIR, CheckError, check, evaluate
from llm_wiki_eval.cli.providers import DEFAULT_MODEL, ProviderError, anthropic_providers
from llm_wiki_eval.core import ArticleResult, FindingsDocument, Providers, RetrievalMode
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


def _raw_sources(count: int) -> str:
    return f"{count} Raw Source{'' if count == 1 else 's'}"


class _PrintedProgress:
    """Lines on stderr: indexing, then one per Article as it starts and one when it is judged."""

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

    def article_judged(self, result: ArticleResult, unsupported: int) -> None:
        claims = len(result.claims)
        score = result.faithfulness_score
        print(
            f"      {claims} Claim{'' if claims == 1 else 's'}, {unsupported} unsupported, "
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
    argv: Sequence[str] | None = None, *, make_providers: MakeProviders = anthropic_providers
) -> int:
    """Return the exit status. Findings do not change it: the report is the interface."""
    args = _parser().parse_args(argv)
    if args.command == "cache":
        return _clear_cache()
    try:
        layout = Layout(wiki_dir=args.wiki_dir, raw_dir=args.raw_dir)
        document: FindingsDocument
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
            )
        else:
            document = check(args.wiki_root, output_dir=args.output, layout=layout)
    except (CheckError, OSError, JudgeError, ProviderError, anthropic.AnthropicError) as error:
        print(f"error: {error}", file=sys.stderr)
        return 2
    count = len(document.findings)
    noun = "finding" if count == 1 else "findings"
    print(f"{count} {noun}. Report: {args.output / 'report.md'}")
    return 0
