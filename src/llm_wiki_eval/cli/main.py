import argparse
import sys
from collections.abc import Callable, Sequence
from pathlib import Path

import anthropic

from llm_wiki_eval.cli.commands import DEFAULT_OUTPUT_DIR, CheckError, check, evaluate
from llm_wiki_eval.cli.providers import DEFAULT_MODEL, ProviderError, anthropic_providers
from llm_wiki_eval.core import ArticleResult, FindingsDocument, Providers
from llm_wiki_eval.judge import JudgeError
from llm_wiki_eval.wiki import DEFAULT_LAYOUT, Layout

MakeProviders = Callable[[str], Providers]
"""Builds the providers bundle for a model ID."""


class _PrintedProgress:
    """One line per Article on stderr as it starts, one when it is judged."""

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
    return parser


def main(
    argv: Sequence[str] | None = None, *, make_providers: MakeProviders = anthropic_providers
) -> int:
    """Return the exit status. Findings do not change it: the report is the interface."""
    args = _parser().parse_args(argv)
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
