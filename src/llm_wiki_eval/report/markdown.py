from collections import Counter
from itertools import groupby

from llm_wiki_eval.core import DefectKind, Finding, FindingsDocument


def _title(finding: Finding) -> str:
    match finding.defect:
        case DefectKind.MISSING_RAW_FIELD:
            return "Structural Defect: missing Raw field"
        case DefectKind.BROKEN_RAW_LINK:
            return "Structural Defect: broken Raw Link"


def _explanation(finding: Finding) -> str:
    match finding.defect:
        case DefectKind.MISSING_RAW_FIELD:
            return "the Article cannot be verified against any Raw Source."
        case DefectKind.BROKEN_RAW_LINK:
            return f"`{finding.evidence}` points to no existing Raw Source."


def _bullet(finding: Finding) -> str:
    line = finding.location.line
    where = f" (line {line})" if line else ""
    return f"- **{_title(finding)}**{where}: {_explanation(finding)}"


def _article_of(finding: Finding) -> str:
    return finding.location.article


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
        totals = Counter(_title(finding) for finding in document.findings)
        rows = [f"| {title} | {total} |" for title, total in sorted(totals.items())]
        blocks.append("\n".join(["| Finding | Count |", "| --- | --- |", *rows]))
        blocks.append("## Findings")
        for article, findings in groupby(
            sorted(document.findings, key=_article_of), key=_article_of
        ):
            blocks.append(f"### {article}")
            blocks.append("\n".join(_bullet(finding) for finding in findings))
    return "\n\n".join(blocks) + "\n"
