from pathlib import Path

from llm_wiki_eval.checks import StructuralCheck
from llm_wiki_eval.core import FindingsDocument
from llm_wiki_eval.report import write_report
from llm_wiki_eval.wiki import load_wiki

DEFAULT_OUTPUT_DIR = Path("llm-wiki-eval-report")


class CheckError(Exception):
    """The run cannot start. The message is meant for the user."""


def check(wiki_root: Path, *, output_dir: Path = DEFAULT_OUTPUT_DIR) -> FindingsDocument:
    """Run the Structural Defect checks on a Wiki and write the reports."""
    if not (wiki_root / "wiki").is_dir():
        raise CheckError(f"no wiki/ directory under {wiki_root}")
    if output_dir.resolve().is_relative_to(wiki_root.resolve()):
        raise CheckError(
            f"output directory {output_dir.resolve()} is inside the Wiki, which is never "
            "written to; pass --output with a directory outside it"
        )

    wiki = load_wiki(wiki_root)
    document = FindingsDocument(
        wiki=str(wiki_root),
        articles_checked=len(wiki.articles),
        findings=tuple(StructuralCheck().run(wiki)),
    )
    write_report(document, output_dir)
    return document
