from pathlib import Path

from llm_wiki_eval.checks import SILENT, Check, FaithfulnessCheck, Progress, StructuralCheck
from llm_wiki_eval.core import FindingsDocument, Providers, RetrievalMode
from llm_wiki_eval.report import write_report
from llm_wiki_eval.retrieval import (
    FullTextRetriever,
    KeywordRetriever,
    Retriever,
    default_cache_dir,
)
from llm_wiki_eval.wiki import DEFAULT_LAYOUT, Layout, UnreadableWikiFileError, Wiki, load_wiki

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


def _load(wiki_root: Path, output_dir: Path, layout: Layout) -> Wiki:
    """The Wiki, once it is known the run can write its reports without touching it."""
    if not (wiki_root / layout.wiki_dir).is_dir():
        raise CheckError(f"no {layout.wiki_dir.as_posix()}/ directory under {wiki_root}")
    if _is_inside_wiki(output_dir, wiki_root, layout):
        raise CheckError(
            f"output directory {output_dir.resolve()} is inside the Wiki, which is never "
            "written to; pass --output with a directory outside it"
        )
    try:
        return load_wiki(wiki_root, layout)
    except UnreadableWikiFileError as error:
        raise CheckError(str(error)) from error


def check(
    wiki_root: Path, *, output_dir: Path = DEFAULT_OUTPUT_DIR, layout: Layout = DEFAULT_LAYOUT
) -> FindingsDocument:
    """Run the Structural Defect checks on a Wiki and write the reports."""
    wiki = _load(wiki_root, output_dir, layout)
    structural: Check = StructuralCheck()
    document = FindingsDocument(
        wiki=str(wiki_root),
        articles_checked=len(wiki.articles),
        findings=tuple(structural.run(wiki)),
    )
    write_report(document, output_dir)
    return document


def evaluate(
    wiki_root: Path,
    *,
    providers: Providers,
    output_dir: Path = DEFAULT_OUTPUT_DIR,
    layout: Layout = DEFAULT_LAYOUT,
    progress: Progress = SILENT,
    retrieval: RetrievalMode = RetrievalMode.KEYWORD,
    cache_dir: Path | None = None,
) -> FindingsDocument:
    """Judge the Claims of each Article against its linked Raw Sources and write the reports.

    Keyword retrieval keeps its index in `cache_dir`, by default the user cache directory.
    """
    wiki = _load(wiki_root, output_dir, layout)
    cache = cache_dir or default_cache_dir()
    if retrieval is RetrievalMode.KEYWORD and _is_inside_wiki(cache, wiki_root, layout):
        raise CheckError(
            f"cache directory {cache.resolve()} is inside the Wiki, which is never written to; "
            "point the cache elsewhere"
        )

    def retriever(judged: Wiki) -> Retriever:
        if retrieval is RetrievalMode.FULL_CONTEXT:
            return FullTextRetriever(judged.raw_sources)
        return KeywordRetriever(judged.raw_sources, judged.root, cache, progress)

    result = FaithfulnessCheck(providers, retriever).evaluate(wiki, progress)
    document = FindingsDocument(
        wiki=str(wiki_root),
        model=providers.llm.name,
        retrieval=retrieval,
        articles_checked=len(result.articles),
        findings=result.findings,
        articles=result.articles,
        raw_sources=result.raw_sources,
    )
    write_report(document, output_dir)
    return document
