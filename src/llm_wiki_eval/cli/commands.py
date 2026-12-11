from pathlib import Path

from llm_wiki_eval.checks import Check, StructuralCheck
from llm_wiki_eval.core import FindingsDocument
from llm_wiki_eval.report import write_report
from llm_wiki_eval.wiki import DEFAULT_LAYOUT, Layout, UnreadableWikiFileError, load_wiki

DEFAULT_OUTPUT_DIR = Path("llm-wiki-eval-report")


class CheckError(Exception):
    """The run cannot start. The message is meant for the user."""


def _is_inside_wiki(path: Path, wiki_root: Path, layout: Layout) -> bool:
    """Compares folder identity, not spelling: letter case and symlinks do not matter."""
    protected = [wiki_root, wiki_root / layout.wiki_dir, wiki_root / layout.raw_dir]
    resolved = path.resolve()
    return any(
        ancestor.samefile(folder)
        for ancestor in (resolved, *resolved.parents)
        if ancestor.exists()
        for folder in protected
        if folder.exists()
    )


def check(
    wiki_root: Path, *, output_dir: Path = DEFAULT_OUTPUT_DIR, layout: Layout = DEFAULT_LAYOUT
) -> FindingsDocument:
    """Run the Structural Defect checks on a Wiki and write the reports."""
    if not (wiki_root / layout.wiki_dir).is_dir():
        raise CheckError(f"no {layout.wiki_dir.as_posix()}/ directory under {wiki_root}")
    if _is_inside_wiki(output_dir, wiki_root, layout):
        raise CheckError(
            f"output directory {output_dir.resolve()} is inside the Wiki, which is never "
            "written to; pass --output with a directory outside it"
        )

    try:
        wiki = load_wiki(wiki_root, layout)
    except UnreadableWikiFileError as error:
        raise CheckError(str(error)) from error
    structural: Check = StructuralCheck()
    document = FindingsDocument(
        wiki=str(wiki_root),
        articles_checked=len(wiki.articles),
        findings=tuple(structural.run(wiki)),
    )
    write_report(document, output_dir)
    return document
