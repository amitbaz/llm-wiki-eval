"""The judge's score in words: a summary, and a report of every disagreement."""

import re

from llm_wiki_eval.bench.judge_score import Disagreement, JudgeResults, JudgeScore
from llm_wiki_eval.bench.labels import LabelCounts
from llm_wiki_eval.core import Verdict
from llm_wiki_eval.report import not_judged_line, produced_by_lines

JUDGE_REPORT = "judge-results.md"
"""The file name of the report."""


def describe_judge_score(score: JudgeScore) -> list[str]:
    """How often the judge was right, by what the right Verdict was."""
    lines = [
        f"Unsupported Claims caught: {score.unsupported_caught} of {score.unsupported} "
        f"({percent(score.caught_share)})",
        f"Supported Claims passed: {score.supported_passed} of {score.supported} "
        f"({percent(score.passed_share)})",
        f"Caught as the wrong kind: {score.contradicted_as_not_found} Contradicted judged Not "
        f"Found, {score.not_found_as_contradicted} Not Found judged Contradicted",
        f"Disagreements: {len(score.disagreements)}",
    ]
    if score.unjudged_claims:
        lines.append(f"Not judged, and left out of these counts: {score.unjudged_claims}")
    return lines


def agent_labels_line(counts: LabelCounts) -> str | None:
    """What the spot check of the Agent Labels found; None without Agent Labels."""
    if not counts.agent_labels:
        return None
    return (
        f"Agent Labels, not checked by a person: a person rejected {counts.spot_check_rejected} "
        f"of {counts.spot_check_sampled} sampled sure labels in the spot check"
    )


def labels_name(counts: LabelCounts | None) -> str:
    """What to call the labels the judge is compared with."""
    return "Labeled Claims and Agent Labels" if counts and counts.agent_labels else "Labeled Claims"


def render_judge_results(results: JudgeResults) -> str:
    """Markdown, with a section for each set of Claims. The Raw Sources are at the end of it, each
    once however many Claims it belongs to."""
    about = [*produced_by_lines(results.produced_by), f"Model: `{results.model}`"]
    if results.wiki is not None:
        about.insert(0, f"Wiki: `{results.wiki}`")
    blocks = ["# Judge test", "\n".join(about)]
    if results.labels:
        counts = results.label_counts
        if counts and (agent_line := agent_labels_line(counts)):
            blocks += [
                f"## {labels_name(counts)}",
                f"The labels are {counts.labeled_claims} Labeled Claims, verified by a person, and "
                f"{counts.agent_labels} Agent Labels, which an agent proposed and a person only "
                "spot-checked. The numbers below count them together.",
                f"{agent_line}.",
                "Each label was given to the judge as it is, against the whole text of the Raw "
                "Sources its Article links to.",
            ]
        else:
            blocks += [
                "## Labeled Claims",
                "Each Labeled Claim was given to the judge as it is, against the whole text of the "
                "Raw Sources its Article links to.",
            ]
        blocks += _score(results.labels)
    if results.ragtruth:
        blocks += [
            "## RAGTruth",
            "Sentences that LLMs wrote from a source text, in which people marked the mistakes. "
            "Each was given to the judge, reworded where it could not stand alone, against that "
            "whole text. The Article text below is the sentence as the LLM wrote it. Marked as "
            "conflicting counts as Contradicted, marked as baseless as Not Found, and not marked "
            "as Supported.",
            "The source texts are not ours to publish, so they are only named here. To read one, "
            "look up its ID under `sources` in the selection file that was judged; the annotators' "
            "notes are there too.",
            *_score(results.ragtruth),
        ]
    return "\n\n".join(blocks) + "\n"


def _score(score: JudgeScore) -> list[str]:
    blocks = ["\n".join(f"- {line}" for line in describe_judge_score(score))]
    if score.claims_not_judged:
        blocks.append("### Claims not judged")
        blocks.append("\n".join(map(not_judged_line, score.claims_not_judged)))
    if score.disagreements:
        blocks.append("### Disagreements")
        for number, each in enumerate(score.disagreements, start=1):
            blocks += [f"#### {number}. {each.claim.text}", _disagreement(each)]
    if score.raw_sources:
        blocks.append("### Raw Sources")
        for path, text in score.raw_sources.items():
            blocks += [f"#### {path}", _fenced(text)]
    return blocks


def _disagreement(found: Disagreement) -> str:
    location = found.claim.location
    where = f"{location.path}, line {location.line}" if location.line else location.path
    lines = [
        f"- Where: {where}",
        f'- Article text: "{found.claim.article_quote}"',
        f"- Label: **{_name(found.expected)}**{_AGENT_LABEL if found.agent_label else ''}. "
        f"{found.expected_reason or ''}".rstrip(),
        *(f'  - `{each.raw_source}`: "{each.quote}"' for each in found.evidence),
        f"- Judge: **{_name(found.judged)}**",
        *(
            f"  - `{each.raw_source}`: **{_name(each.verdict)}**. {each.reason}"
            for each in found.verdicts
        ),
    ]
    if joint := found.joint_verdict:
        paths = ", ".join(f"`{path}`" for path in joint.raw_sources)
        lines.append(f"  - {paths} together: {joint.reason}")
    return "\n".join(lines)


_AGENT_LABEL = ", an Agent Label, not checked by a person"


def _fenced(text: str) -> str:
    """As one code block, whatever fences the text holds."""
    longest = max((len(run) for run in re.findall(r"`+", text)), default=0)
    fence = "`" * max(3, longest + 1)
    return f"{fence}\n{text.rstrip('\n')}\n{fence}"


def _name(verdict: Verdict) -> str:
    return verdict.value.replace("_", " ").title()


def percent(share: float | None) -> str:
    return "n/a" if share is None else f"{share:.0%}"
