"""Scores Findings against the Answer Key."""

from collections import Counter
from collections.abc import Iterable, Iterator, Mapping
from dataclasses import dataclass
from enum import StrEnum
from typing import Literal

from llm_wiki_eval.bench.answer_key import AnswerKey, FaultType, PlantedFault
from llm_wiki_eval.bench.baseline import BaselineResult
from llm_wiki_eval.bench.judge_score import JudgeScore, share
from llm_wiki_eval.bench.labels import LabelCounts
from llm_wiki_eval.bench.misses import LostAt, lost_at, overlap, quoted_span, shows_fault
from llm_wiki_eval.core import (
    BlendedContradiction,
    Finding,
    FindingsDocument,
    FrozenModel,
    GitCommit,
    LLMUsage,
    MisattributedClaim,
    ProducedBy,
    RetrievalMode,
    RunUsage,
    StructuralDefect,
    UnsupportedClaim,
)
from llm_wiki_eval.wiki import Wiki


class Detection(StrEnum):
    """The Findings about faithfulness, all but a Misattributed Claim able to report a Planted
    Fault, and what a baseline reports instead."""

    LITERAL_NOT_IN_RAW = "literal_not_in_raw"
    """Only in a `bench.json` from before the literal check was dropped, kept so that `compare`
    still reads one."""
    UNSUPPORTED_CLAIM = "unsupported_claim"
    BLENDED_CONTRADICTION = "blended_contradiction"
    MISATTRIBUTED_CLAIM = "misattributed_claim"
    LOW_FAITHFULNESS = "low_faithfulness"
    """A sentence a baseline scored below 1.0."""


_DETECTED_BY = {
    FaultType.SWAPPED_LITERAL: {Detection.UNSUPPORTED_CLAIM},
    FaultType.INVENTED_CLAIM: {Detection.UNSUPPORTED_CLAIM},
    FaultType.NEGATED_CLAIM: {Detection.UNSUPPORTED_CLAIM},
    FaultType.BLENDED_CONTRADICTION: {Detection.BLENDED_CONTRADICTION},
}
_DETECTED_BY_BASELINE = {
    FaultType.SWAPPED_LITERAL: {Detection.LOW_FAITHFULNESS},
    FaultType.INVENTED_CLAIM: {Detection.LOW_FAITHFULNESS},
    FaultType.NEGATED_CLAIM: {Detection.LOW_FAITHFULNESS},
}
"""A low score says only that something is unsupported, not that Raw Sources disagree."""


class FaultScore(FrozenModel):
    """How one Planted Fault type was detected. A baseline's flagged sentences are
    counted as its Findings."""

    planted: int
    caught: int
    """Faults with at least one matching Finding."""
    recall: float | None
    """caught / planted; None when none was planted."""
    matching_findings: int
    """Findings of a type that can report this fault, on a fault of this type."""
    false_alarms: int
    """Findings of a type that can report this fault, on text no fault changed or with no line. A
    Finding on a fault it cannot report is neither a match nor a false alarm, nor is one whose
    Claim has a whole sentence for a quote and does not hold the fault in it. A false
    Unsupported Claim does not say which fault it took itself for, so it counts against swapped
    literals, invented claims and negated claims alike."""
    precision: float | None
    """matching_findings / (matching_findings + false_alarms); None when there is neither, or when
    none was planted: nothing could match."""
    caught_by: dict[Detection, int]
    """Faults caught by each type of Finding; one fault can be caught by several."""
    missed: tuple[int, ...]
    """The ids of the faults not caught."""


class FaultOutcome(FrozenModel):
    """What became of one Planted Fault."""

    fault: PlantedFault
    """As in the Answer Key, so that two results can be compared without it."""
    caught_by: tuple[Detection, ...]
    """The types of Finding that caught it; empty for a missed fault."""
    lost_at: LostAt | None
    """Where a missed fault was lost; None for a caught one."""


class CleanScore(FrozenModel):
    """What was reported on the unmodified copy, all of it taken for false alarms."""

    false_alarms: dict[Detection, int]
    claims: int
    flagged_claims: int
    """Claims reported as Unsupported, Misattributed or as a Blended Contradiction."""
    false_alarm_rate: float | None
    """flagged_claims / claims; None with no Claims."""


class BaselineCleanScore(FrozenModel):
    """What a baseline reported on the unmodified copy, all of it taken for false alarms."""

    sentences: int
    """Those it gave a score."""
    flagged_sentences: int
    """Sentences scored below 1.0."""
    false_alarm_rate: float | None
    """flagged_sentences / sentences; None with no sentences."""


class BaselineRun(FrozenModel):
    """The scores of an off-the-shelf metric on the same Planted Faults. It scores each sentence,
    against the passages the run's retrieval mode gives; one scored below 1.0 is taken for a
    Finding on that sentence."""

    name: str
    scores: dict[FaultType, FaultScore]
    """Without blended contradictions, which a baseline cannot report."""
    clean: BaselineCleanScore
    sentences_not_scored: int = 0
    """In all copies together. A Planted Fault in one counts as missed."""
    usage: LLMUsage
    """What scoring all copies took."""


class BenchRun(FrozenModel):
    """The scores of one retrieval mode."""

    retrieval: RetrievalMode
    scores: dict[FaultType, FaultScore]
    """Over all seeds together."""
    faults: tuple[FaultOutcome, ...]
    """Every Planted Fault of every seed, in the order of the Answer Key."""
    clean: CleanScore
    usage: RunUsage
    """What judging all copies took together, without the baseline."""
    baseline: BaselineRun | None = None
    """None when the run had no baseline."""


class BenchResults(FrozenModel):
    """The contents of `bench.json`. Bump `schema_version` when the format changes."""

    schema_version: Literal[2, 3] = 3
    produced_by: ProducedBy | None = None
    """None only in a file of schema version 2, from before this was recorded."""
    wiki: str
    wiki_commit: GitCommit | None = None
    """None when git tracked no file under the Wiki's folder. Files from before this was added,
    including early ones of schema version 3, load with None."""
    model: str
    """The LLM that judged the Claims."""
    extraction_model: str | None = None
    """The LLM that extracted the Claims, often the same; None in a file from before this was
    recorded, when it always was."""
    seeds: tuple[int, ...]
    faults_per_type: int
    """As asked for, for each seed; blended contradictions do not follow it."""
    runs: tuple[BenchRun, ...]
    labels: JudgeScore | None = None
    """How the judge did on the labels of the Wiki: Labeled Claims, and Agent Labels if their
    spot check passed; None when the run was given none."""
    label_counts: LabelCounts | None = None
    """Who checked the `labels`; None without them, and in files from before this was recorded,
    when every label was a Labeled Claim."""


def _detection(finding: Finding) -> Detection | None:
    match finding:
        case UnsupportedClaim():
            return Detection.UNSUPPORTED_CLAIM
        case BlendedContradiction():
            return Detection.BLENDED_CONTRADICTION
        case MisattributedClaim():
            return Detection.MISATTRIBUTED_CLAIM
        case StructuralDefect():
            return None


def _span(
    finding: UnsupportedClaim | BlendedContradiction | MisattributedClaim, text: str
) -> tuple[int, int] | None:
    """The Article text a Finding is about."""
    return quoted_span(text, finding.location.line, finding.article_quote)


@dataclass(frozen=True)
class _Flag:
    """A Finding, or what a baseline reports instead, as far as scoring needs it."""

    detection: Detection
    seed: int
    """Of the copy it is about."""
    path: str
    span: tuple[int, int] | None
    not_shown: frozenset[int] = frozenset()
    """The ids of faults it may not be about, although its text has them."""


def score(
    key: AnswerKey, corrupted: Mapping[int, Wiki], documents: Mapping[int, FindingsDocument]
) -> tuple[dict[FaultType, FaultScore], tuple[FaultOutcome, ...]]:
    """Matches each Finding to the faults of a type it can report whose text it overlaps, and
    traces each fault none matches. The copies and the results of judging them are given by seed.

    A Claim whose quote is its whole sentence, for want of a verbatim one, may be about another part
    of it, so it must also hold the fault."""
    texts = {
        (seed, article.path): article.text
        for seed, wiki in corrupted.items()
        for article in wiki.articles
    }
    flags = [
        flag for seed, document in documents.items() for flag in _flags(key, seed, document, texts)
    ]
    scores, caught_by = _score(key, flags, _DETECTED_BY)
    outcomes = tuple(
        FaultOutcome(
            fault=fault,
            caught_by=tuple(sorted(caught_by[fault.id])),
            lost_at=None
            if caught_by[fault.id]
            else lost_at(fault, texts[fault.seed, fault.location.path], documents[fault.seed]),
        )
        for fault in key.faults
    )
    return scores, outcomes


def _flags(
    key: AnswerKey, seed: int, document: FindingsDocument, texts: Mapping[tuple[int, str], str]
) -> Iterator[_Flag]:
    unsure = {
        (judged.claim.location, judged.claim.text)
        for article in document.articles
        for judged in article.claims
        if judged.claim.sentence_quoted_instead
    }
    for finding in document.findings:
        if isinstance(finding, StructuralDefect) or not (detection := _detection(finding)):
            continue
        path = finding.location.path
        text = texts.get((seed, path), "")
        span = _span(finding, text)
        not_shown: frozenset[int] = frozenset()
        if span and (finding.location, finding.claim) in unsure:
            not_shown = frozenset(
                fault.id
                for fault in key.faults
                if (fault.seed, fault.location.path) == (seed, path)
                and not shows_fault(fault, text, finding.claim, span)
            )
        yield _Flag(detection, seed, path, span, not_shown)


def _score(
    key: AnswerKey,
    flags: Iterable[_Flag],
    detected_by: Mapping[FaultType, set[Detection]],
) -> tuple[dict[FaultType, FaultScore], dict[int, set[Detection]]]:
    """The score of each type, and what caught each fault, by its id.

    `detected_by` tells what can report each type of fault. Types not in it are not scored, and
    what is reported on one is neither a match nor a false alarm."""
    matching: Counter[FaultType] = Counter()
    false_alarms: Counter[Detection] = Counter()
    caught_by: dict[int, set[Detection]] = {fault.id: set() for fault in key.faults}
    for flag in flags:
        detection, span = flag.detection, flag.span
        touched = [
            fault
            for fault in key.faults
            if (fault.seed, fault.location.path) == (flag.seed, flag.path)
            and span is not None
            and overlap(span, fault.span)
        ]
        hits = [
            fault
            for fault in touched
            if detection in detected_by.get(fault.type, ()) and fault.id not in flag.not_shown
        ]
        for fault in hits:
            caught_by[fault.id].add(detection)
        matching.update({fault.type for fault in hits})
        if not touched:
            false_alarms[detection] += 1

    def of_type(fault_type: FaultType) -> FaultScore:
        faults: list[PlantedFault] = [fault for fault in key.faults if fault.type is fault_type]
        caught = [fault for fault in faults if caught_by[fault.id]]
        alarms = sum(false_alarms[detection] for detection in detected_by[fault_type])
        detections = Counter(detection for fault in caught for detection in caught_by[fault.id])
        return FaultScore(
            planted=len(faults),
            caught=len(caught),
            recall=share(len(caught), len(faults)),
            matching_findings=matching[fault_type],
            false_alarms=alarms,
            precision=share(matching[fault_type], matching[fault_type] + alarms)
            if faults
            else None,
            caught_by=dict(sorted(detections.items())),
            missed=tuple(fault.id for fault in faults if not caught_by[fault.id]),
        )

    return {fault_type: of_type(fault_type) for fault_type in detected_by}, caught_by


def score_clean(document: FindingsDocument) -> CleanScore:
    detections = Counter(
        detection for finding in document.findings if (detection := _detection(finding))
    )
    claims = sum(len(article.claims) for article in document.articles)
    flagged = (
        detections[Detection.UNSUPPORTED_CLAIM]
        + detections[Detection.BLENDED_CONTRADICTION]
        + detections[Detection.MISATTRIBUTED_CLAIM]
    )
    return CleanScore(
        false_alarms=dict(sorted((kind, count) for kind, count in detections.items() if count)),
        claims=claims,
        flagged_claims=flagged,
        false_alarm_rate=share(flagged, claims),
    )


def score_baseline(
    name: str,
    key: AnswerKey,
    corrupted: Mapping[int, BaselineResult],
    clean: BaselineResult,
    usage: LLMUsage,
) -> BaselineRun:
    """Matches each flagged sentence to the faults of a type it can report that it overlaps.
    `corrupted` gives the result of each seed's copy."""
    flags = [
        _Flag(Detection.LOW_FAITHFULNESS, seed, sentence.path, sentence.span)
        for seed, result in corrupted.items()
        for sentence in result.flagged
    ]
    scores, _ = _score(key, flags, _DETECTED_BY_BASELINE)
    return BaselineRun(
        name=name,
        scores=scores,
        clean=BaselineCleanScore(
            sentences=clean.sentences,
            flagged_sentences=len(clean.flagged),
            false_alarm_rate=share(len(clean.flagged), clean.sentences),
        ),
        sentences_not_scored=sum(each.not_scored for each in (*corrupted.values(), clean)),
        usage=usage,
    )
