import re
from collections import Counter
from itertools import groupby

from llm_wiki_eval.checks import details
from llm_wiki_eval.core import (
    ArticleResult,
    ArticleSentence,
    BlendedContradiction,
    DefectKind,
    Finding,
    FindingsDocument,
    JointVerdict,
    MisattributedClaim,
    NotJudgedClaim,
    NotJudgedReason,
    ProducedBy,
    RetrievalMode,
    SourceVerdict,
    StructuralDefect,
    UnsupportedClaim,
    Verdict,
)

_RETRIEVAL_NAMES = {
    RetrievalMode.HYBRID: "hybrid (best-matching passages of each Raw Source)",
    RetrievalMode.FULL_CONTEXT: "full context (the whole text of each Raw Source)",
}

_VERDICT_NAMES = {
    Verdict.SUPPORTED: "Supported",
    Verdict.CONTRADICTED: "Contradicted",
    Verdict.NOT_FOUND: "Not Found",
}

_NOT_JUDGED_REASONS = {
    NotJudgedReason.NO_RAW_LINK: "It has no Raw Link.",
    NotJudgedReason.NO_EXISTING_RAW_SOURCE: "None of its Raw Links leads to a Raw Source.",
    NotJudgedReason.CUT_OFF_ANSWER: "The LLM's answer was cut off.",
    NotJudgedReason.REFUSED_ANSWER: "The LLM refused to answer.",
    NotJudgedReason.UNREADABLE_ANSWER: "The LLM's answer could not be read.",
    NotJudgedReason.PROMPT_TOO_LONG: "The question was too long for the LLM.",
}


def _describe(finding: StructuralDefect) -> tuple[str, str]:
    """The title and explanation of a Structural Defect."""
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


def finding_title(finding: Finding) -> str:
    match finding:
        case StructuralDefect():
            return _describe(finding)[0]
        case UnsupportedClaim():
            return f"Unsupported Claim ({_VERDICT_NAMES[finding.verdict]})"
        case BlendedContradiction():
            return "Blended Contradiction"
        case MisattributedClaim():
            return "Misattributed Claim"


def _quoted(text: str, indent: str) -> str:
    return "\n".join(f"{indent}> {line}".rstrip() for line in text.splitlines())


def _bullet(finding: Finding) -> str:
    line = finding.location.line
    match finding:
        case StructuralDefect():
            title, explanation = _describe(finding)
            where = f" (line {line})" if line else ""
            return f"- **{title}**{where}: {explanation}"
        case UnsupportedClaim():
            lines = _claim_lines(finding)
            if finding.comparative:
                lines.append("  - Comparative Claim: it is about how Raw Sources relate.")
            if finding.joint_verdict:
                lines.append(_joint_line(finding.joint_verdict))
            return "\n".join([*lines, *(_source_lines(source) for source in finding.sources)])
        case BlendedContradiction():
            sources = (*finding.supported_by, *finding.contradicted_by)
            return "\n".join(
                [
                    *_claim_lines(finding),
                    *(_source_lines(source) for source in sources),
                    "  - No `Status: Disputed` block marks the disagreement.",
                ]
            )
        case MisattributedClaim():
            return "\n".join(
                [
                    *_claim_lines(finding),
                    _source_lines(finding.supported_by, note=" (not linked)"),
                    *(_source_lines(source) for source in finding.sources),
                    "  - The Article does not link to the Raw Source that supports the Claim.",
                ]
            )


def _claim_lines(
    finding: UnsupportedClaim | BlendedContradiction | MisattributedClaim,
) -> list[str]:
    line = finding.location.line
    where = f" (line {line})" if line else " (line not found)"
    return [
        f"- **{finding_title(finding)}**{where}: {finding.claim}",
        f'  - Article text: "{finding.article_quote}"',
    ]


def _source_lines(source: SourceVerdict, note: str = "") -> str:
    verdict = f"  - `{source.raw_source}`{note}: **{_VERDICT_NAMES[source.verdict]}**. "
    if source.passage is None:
        return f"{verdict}{source.reason} (Judged against the whole Raw Source.)"
    return f"{verdict}{source.reason}\n    Raw evidence:\n\n{_quoted(source.passage, '    ')}\n"


def _joint_line(joint: JointVerdict) -> str:
    paths = ", ".join(f"`{path}`" for path in joint.raw_sources)
    return (
        f"  - {paths} together: **{_VERDICT_NAMES[joint.verdict]}**. {joint.reason} "
        "(Judged against the whole Raw Sources.)"
    )


def _path_of(finding: Finding) -> str:
    return finding.location.path


def _score(article: ArticleResult) -> str:
    if article.faithfulness_score is not None:
        return f"{article.faithfulness_score:.0%}"
    return "n/a (no Claims judged)" if article.claims_not_judged else "n/a (no Claims)"


def not_judged_line(unjudged: NotJudgedClaim) -> str:
    """A bullet with the Claim, where it is and why it has no Verdict."""
    claim = unjudged.claim
    line = claim.location.line
    where = f" (line {line})" if line else " (line not found)"
    reason = _NOT_JUDGED_REASONS[unjudged.reason]
    return f"- `{claim.location.path}`{where}: {claim.text}\n  - {reason}"


def _sentence_line(sentence: ArticleSentence) -> str:
    """A bullet with where the sentence is, and its text on one line."""
    location = sentence.location
    return f"- `{location.path}` (line {location.line}): {' '.join(sentence.text.split())}"


_ONLY_LINK_RE = re.compile(r"\[[^\]]*\]\([^)]*\)\.?")


def _coverage(document: FindingsDocument) -> str:
    unchecked = sum(len(each.unchecked_sentences) for each in document.articles)
    nothing = sum(len(each.sentences_with_nothing_to_check) for each in document.articles)
    lost = sum(len(each.sentences_with_lost_details) for each in document.articles)
    lines = [
        f"- Articles judged: {len(document.articles)}",
        f"- Articles not judged: {len(document.articles_not_judged)}",
        f"- Claims not judged: {sum(each.unjudged_claims for each in document.articles)}",
        f"- Unchecked Sentences: {unchecked}",
        f"- Sentences with nothing to check: {nothing}",
        f"- Sentences with Lost Details: {lost}",
    ]
    if document.articles_left_out:
        lines.append(f"- Left out by --articles or --max-articles: {document.articles_left_out}")
    return "\n".join(lines)


def produced_by_lines(produced_by: ProducedBy) -> list[str]:
    """Which evaluator wrote a report and when, for the lines below its title."""
    return [
        f"Evaluator: llm-wiki-eval {produced_by.version}",
        f"Run started: {produced_by.started_at:%Y-%m-%d %H:%M:%S} UTC",
    ]


def render_markdown(document: FindingsDocument) -> str:
    count = len(document.findings)
    header = [f"Wiki: `{document.wiki}`"]
    if document.produced_by:
        header += produced_by_lines(document.produced_by)
    if document.model:
        header.append(f"Model: `{document.model}`")
    if document.extraction_model != document.model:
        header.append(f"Extraction model: `{document.extraction_model}`")
    if document.retrieval:
        header.append(f"Retrieval: {_RETRIEVAL_NAMES[document.retrieval]}")
    header.append(f"Articles checked: {document.articles_checked}")
    if usage := document.usage:
        cached = f", {usage.cache_read_tokens:,} of it cached" if usage.cache_read_tokens else ""
        cost = "unknown" if usage.cost_usd is None else f"${usage.cost_usd:.4f}"
        header.append(
            f"Run: {usage.claims} Claims, LLM calls: {usage.llm_calls} "
            f"({usage.input_tokens:,} input{cached}, {usage.output_tokens:,} output tokens), "
            f"cost {cost}, {usage.duration_seconds:.0f} s"
        )
    blocks = ["# Wiki evaluation report", "\n".join(header), "## Summary"]
    judging = document.model is not None
    if judging:
        blocks.append(_coverage(document))
    if not count:
        blocks.append("No findings.")
    else:
        totals = Counter(finding_title(finding) for finding in document.findings)
        rows = [f"| {title} | {total} |" for title, total in sorted(totals.items())]
        blocks.append("\n".join(["| Finding | Count |", "| --- | --- |", *rows]))
    if document.articles:
        worst_first = sorted(
            document.articles,
            key=lambda article: (
                article.faithfulness_score is None,
                article.faithfulness_score or 0.0,
            ),
        )
        rows = [
            f"| {article.path} | {_score(article)} "
            f"| {article.supported_claims} | {article.judged_claims} "
            f"| {article.unjudged_claims} | {len(article.unchecked_sentences)} |"
            for article in worst_first
        ]
        blocks.append("## Faithfulness Score per Article")
        blocks.append(
            "Share of each Article's judged Claims that its linked Raw Sources support, worst "
            "first."
        )
        blocks.append(
            "\n".join(
                [
                    "| Article | Faithfulness Score | Supported Claims | Judged Claims "
                    "| Claims not judged | Unchecked Sentences |",
                    "| --- | --- | --- | --- | --- | --- |",
                    *rows,
                ]
            )
        )
    if document.articles_not_judged:
        rows = [
            f"| {article.path} | {_NOT_JUDGED_REASONS[article.reason]} |"
            for article in document.articles_not_judged
        ]
        blocks.append("## Articles not judged")
        blocks.append("These Articles have no Faithfulness Score, and may hold mistakes.")
        blocks.append("\n".join(["| Article | Reason |", "| --- | --- |", *rows]))
    unjudged = [claim for article in document.articles for claim in article.claims_not_judged]
    if unjudged:
        blocks.append("## Claims not judged")
        blocks.append("These Claims count in no Faithfulness Score, and may be wrong.")
        blocks.append("\n".join(map(not_judged_line, unjudged)))
    unchecked = [each for article in document.articles for each in article.unchecked_sentences]
    if unchecked:
        blocks.append("## Unchecked Sentences")
        blocks.append(
            "The LLM took no Claim from these sentences and did not say that they hold nothing to "
            "check. They count in no Faithfulness Score, and may be wrong."
        )
        blocks.append("\n".join(map(_sentence_line, unchecked)))
    doubtful = [
        (each, held)
        for article in document.articles
        for each in article.sentences_with_nothing_to_check
        if not _ONLY_LINK_RE.fullmatch(each.text) and (held := details(each.text))
    ]
    if doubtful:
        blocks.append("## Nothing to check, but with details")
        blocks.append(
            "The LLM said that these sentences assert nothing, so they were not judged. They hold "
            "a number, inline code or a negation, so check for yourself whether that is right."
        )
        blocks.append(
            "\n".join(
                f"{_sentence_line(each)}\n  - Holds: {', '.join(held)}" for each, held in doubtful
            )
        )
    incomplete = [
        each for article in document.articles for each in article.sentences_with_lost_details
    ]
    if incomplete:
        blocks.append("## Lost Details")
        blocks.append(
            "These numbers, pieces of inline code and negations are in no Claim taken from their "
            "sentence, so they were not judged and may be wrong."
        )
        blocks.append(
            "\n".join(
                f"{_sentence_line(each)}\n  - Lost: {', '.join(each.lost_details)}"
                for each in incomplete
            )
        )
    if judging:
        blocks.append("## Not measured")
        blocks.append(
            "Omissions are not measured: this report does not say what a Raw Source holds that no "
            "Article carries."
        )
        blocks.append(
            "Table rows are sent to the LLM but not counted: a table row that was skipped is not "
            "listed as an Unchecked Sentence. Titles, headings and code blocks are not checked."
        )
        blocks.append(
            "Only numbers in digits, inline code and negations are looked for in the Claims of "
            "their sentence, by comparing words. A lost condition, name or other detail is not "
            "listed, so a sentence that is not listed may still have lost one."
        )
    if count:
        blocks.append("## Findings")
        for path, findings in groupby(sorted(document.findings, key=_path_of), key=_path_of):
            blocks.append(f"### {path}")
            blocks.append("\n".join(_bullet(finding) for finding in findings))
    return "\n\n".join(blocks) + "\n"
