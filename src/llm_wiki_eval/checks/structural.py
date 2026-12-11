from pathlib import Path

from llm_wiki_eval.checks.literals import appears_in, candidates_in, normalize
from llm_wiki_eval.core import DefectKind, Finding, FindingType, Location
from llm_wiki_eval.wiki import Article, Index, RawSource, Wiki


def _defect(
    file: Article | RawSource | Index,
    kind: DefectKind,
    *,
    line: int | None = None,
    evidence: str | None = None,
) -> Finding:
    return Finding(
        type=FindingType.STRUCTURAL_DEFECT,
        defect=kind,
        location=Location(path=file.path, line=line),
        evidence=evidence,
    )


def _raw_link_defects(article: Article) -> list[Finding]:
    if not article.raw_links:
        # Archived Articles are compiled from other Articles, so they link to no Raw Source.
        return [] if article.archived else [_defect(article, DefectKind.NO_RAW_LINK)]
    defects: list[Finding] = []
    seen: set[Path] = set()
    for link in article.raw_links:
        if link.resolved in seen:
            continue
        seen.add(link.resolved)
        if not link.in_raw:
            kind = DefectKind.RAW_LINK_OUTSIDE_RAW
        elif not link.resolved.is_file():
            kind = DefectKind.BROKEN_RAW_LINK
        else:
            continue
        defects.append(_defect(article, kind, line=link.line, evidence=link.target))
    return defects


def _literal_defects(article: Article, wiki: Wiki) -> list[Finding]:
    """Literals checked only against Raw Sources the Article links to; none linked, none checked."""
    linked = {link.resolved for link in article.raw_links}
    evidence = [normalize(raw.body) for raw in wiki.raw_sources if raw.resolved in linked]
    if not evidence:
        return []
    return [
        _defect(article, DefectKind.LITERAL_NOT_IN_RAW, line=literal.line, evidence=literal.value)
        for literal in candidates_in(article.text)
        if not any(appears_in(text, literal) for text in evidence)
    ]


def _unreferenced_raw_sources(wiki: Wiki) -> list[Finding]:
    linked = {link.resolved for article in wiki.articles for link in article.raw_links}
    return [
        _defect(raw, DefectKind.UNREFERENCED_RAW_SOURCE)
        for raw in wiki.raw_sources
        if raw.resolved not in linked and not raw.logged_no_material
    ]


def _index_drift(wiki: Wiki) -> list[Finding]:
    """Only an index that lists something is checked, and dates only where both sides record one."""
    index = wiki.index
    if index is None or not index.entries:
        return []
    updated = {article.path: article.updated for article in wiki.articles}
    findings: list[Finding] = []
    for entry in index.entries:
        if entry.article is None:
            findings.append(
                _defect(
                    index,
                    DefectKind.INDEX_ENTRY_WITHOUT_ARTICLE,
                    line=entry.line,
                    evidence=entry.target,
                )
            )
        elif entry.updated and updated[entry.article] and entry.updated != updated[entry.article]:
            findings.append(
                _defect(
                    index,
                    DefectKind.STALE_INDEX_DATE,
                    line=entry.line,
                    evidence=f"{entry.target}: index says {entry.updated}, "
                    f"Article says {updated[entry.article]}",
                )
            )
    listed = {entry.article for entry in index.entries}
    findings.extend(
        _defect(index, DefectKind.ARTICLE_NOT_IN_INDEX, evidence=article.path)
        for article in wiki.articles
        if article.path not in listed
    )
    return findings


class StructuralCheck:
    """Structural Defects: wiki-shape problems detectable without judgment."""

    def run(self, wiki: Wiki) -> list[Finding]:
        return [
            finding
            for article in wiki.articles
            for finding in [*_raw_link_defects(article), *_literal_defects(article, wiki)]
        ] + [*_unreferenced_raw_sources(wiki), *_index_drift(wiki)]
