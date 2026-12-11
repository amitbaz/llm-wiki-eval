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


def _bullet(finding: Finding) -> str:
    title, explanation = _describe(finding)
    line = finding.location.line
    where = f" (line {line})" if line else ""
    return f"- **{title}**{where}: {explanation}"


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
        totals = Counter(_describe(finding)[0] for finding in document.findings)
        rows = [f"| {title} | {total} |" for title, total in sorted(totals.items())]
        blocks.append("\n".join(["| Finding | Count |", "| --- | --- |", *rows]))
        blocks.append("## Findings")
        for article, findings in groupby(
            sorted(document.findings, key=_article_of), key=_article_of
        ):
            blocks.append(f"### {article}")
            blocks.append("\n".join(_bullet(finding) for finding in findings))
    return "\n\n".join(blocks) + "\n"
