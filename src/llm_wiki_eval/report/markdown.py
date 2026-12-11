from collections import Counter
from itertools import groupby

from llm_wiki_eval.core import DefectKind, Finding, FindingsDocument


def _describe(finding: Finding) -> tuple[str, str]:
    """The title and explanation of a Finding."""
    match finding.defect:
        case DefectKind.NO_RAW_LINK:
            return (
                "Structural Defect: no Raw Link",
                "the Article links to no Raw Source, so its Claims cannot be judged.",
            )
        case DefectKind.BROKEN_RAW_LINK:
            return (
                "Structural Defect: broken Raw Link",
                f"`{finding.evidence}` points to no existing Raw Source.",
            )
        case DefectKind.RAW_LINK_OUTSIDE_RAW:
            return (
                "Structural Defect: Raw Link outside raw",
                f"`{finding.evidence}` points outside the raw folder, where Raw Sources live.",
            )
        case DefectKind.UNREFERENCED_RAW_SOURCE:
            return (
                "Structural Defect: unreferenced Raw Source",
                "no Article links to this Raw Source, and the log does not record it as "
                "adding no material.",
            )
        case DefectKind.STALE_INDEX_DATE:
            return (
                "Structural Defect: stale index date",
                f"the Updated date differs from the Article's ({finding.evidence}).",
            )
        case DefectKind.INDEX_ENTRY_WITHOUT_ARTICLE:
            return (
                "Structural Defect: index entry without Article",
                f"`{finding.evidence}` is listed but no Article file is there.",
            )
        case DefectKind.ARTICLE_NOT_IN_INDEX:
            return (
                "Structural Defect: Article not in index",
                f"`{finding.evidence}` is not listed in the index.",
            )
        case DefectKind.LITERAL_NOT_IN_RAW:
            return (
                "Structural Defect: literal not in Raw Sources",
                f"`{finding.evidence}` is not found verbatim in the linked Raw Sources.",
            )


def _bullet(finding: Finding) -> str:
    title, explanation = _describe(finding)
    line = finding.location.line
    where = f" (line {line})" if line else ""
    return f"- **{title}**{where}: {explanation}"


def _path_of(finding: Finding) -> str:
    return finding.location.path


def render_markdown(document: FindingsDocument) -> str:
    count = len(document.findings)
    blocks = [
        "# Wiki evaluation report",
        f"Wiki: `{document.wiki}`\nArticles checked: {document.articles_checked}",
        "## Summary",
    ]
    if not count:
        blocks.append("No findings.")
    else:
        totals = Counter(_describe(finding)[0] for finding in document.findings)
        rows = [f"| {title} | {total} |" for title, total in sorted(totals.items())]
        blocks.append("\n".join(["| Finding | Count |", "| --- | --- |", *rows]))
        blocks.append("## Findings")
        for path, findings in groupby(sorted(document.findings, key=_path_of), key=_path_of):
            blocks.append(f"### {path}")
            blocks.append("\n".join(_bullet(finding) for finding in findings))
    return "\n\n".join(blocks) + "\n"
