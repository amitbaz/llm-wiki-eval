from llm_wiki_eval.core import DefectKind, Finding, FindingType, Location
from llm_wiki_eval.wiki import Article, Wiki


def _defect(
    article: Article, kind: DefectKind, *, line: int | None = None, evidence: str | None = None
) -> Finding:
    return Finding(
        type=FindingType.STRUCTURAL_DEFECT,
        defect=kind,
        location=Location(article=article.path, line=line),
        evidence=evidence,
    )


def _raw_field_defects(article: Article) -> list[Finding]:
    if not article.raw_links:
        # Archived Articles are compiled from other Articles, so they have no Raw field.
        return [] if article.archived else [_defect(article, DefectKind.MISSING_RAW_FIELD)]
    return [
        _defect(article, DefectKind.BROKEN_RAW_LINK, line=link.line, evidence=link.target)
        for link in article.raw_links
        if not link.resolved.is_file()
    ]


class StructuralCheck:
    """Structural Defects: wiki-shape problems detectable without judgment."""

    def run(self, wiki: Wiki) -> list[Finding]:
        return [finding for article in wiki.articles for finding in _raw_field_defects(article)]
