import argparse
import sys
from collections.abc import Sequence
from pathlib import Path

from llm_wiki_eval.cli.commands import DEFAULT_OUTPUT_DIR, CheckError, check
from llm_wiki_eval.wiki import DEFAULT_LAYOUT, Layout


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="llm-wiki-eval",
        description="Read-only faithfulness evaluator for LLM wikis (Karpathy's pattern).",
    )
    commands = parser.add_subparsers(required=True, metavar="command")
    check_command = commands.add_parser("check", help="run the free, deterministic checks")
    check_command.add_argument(
        "wiki_root", type=Path, help="folder holding the raw and wiki folders"
    )
    check_command.add_argument(
        "--wiki-dir",
        type=Path,
        default=DEFAULT_LAYOUT.wiki_dir,
        help="folder of Articles, relative to wiki_root (default: %(default)s)",
    )
    check_command.add_argument(
        "--raw-dir",
        type=Path,
        default=DEFAULT_LAYOUT.raw_dir,
        help="folder of Raw Sources, relative to wiki_root (default: %(default)s)",
    )
    check_command.add_argument(
        "-o",
        "--output",
        type=Path,
        default=DEFAULT_OUTPUT_DIR,
        help="directory for report.md and findings.json (default: ./%(default)s)",
    )
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    """Return the exit status. Findings do not change it: the report is the interface."""
    args = _parser().parse_args(argv)
    try:
        layout = Layout(wiki_dir=args.wiki_dir, raw_dir=args.raw_dir)
        document = check(args.wiki_root, output_dir=args.output, layout=layout)
    except (CheckError, OSError) as error:
        print(f"error: {error}", file=sys.stderr)
        return 2
    count = len(document.findings)
    noun = "finding" if count == 1 else "findings"
    print(f"{count} {noun}. Report: {args.output / 'report.md'}")
    return 0
