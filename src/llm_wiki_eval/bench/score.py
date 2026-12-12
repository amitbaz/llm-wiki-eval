"""Scores Findings against the Answer Key."""

from collections import Counter
from collections.abc import Iterable, Mapping
from dataclasses import dataclass
from enum import StrEnum
from typing import Literal

from llm_wiki_eval.bench.answer_key import AnswerKey, FaultType, PlantedFault
from llm_wiki_eval.bench.baseline import BaselineResult
from llm_wiki_eval.bench.judge_score import JudgeScore
from llm_wiki_eval.bench.misses import LostAt, lost_at, quoted_span
from llm_wiki_eval.core import (
    BlendedContradiction,
    DefectKind,
    Finding,
    FindingsDocument,
    FrozenModel,
    LLMUsage,
    MisattributedClaim,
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
    UNSUPPORTED_CLAIM = "unsupported_claim"
    BLENDED_CONTRADICTION = "blended_contradiction"
    MISATTRIBUTED_CLAIM = "misattributed_claim"
    LOW_FAITHFULNESS = "low_faithfulness"
    """A sentence a baseline scored below 1.0."""


_DETECTED_BY = {
    FaultType.SWAPPED_LITERAL: {Detection.LITERAL_NOT_IN_RAW, Detection.UNSUPPORTED_CLAIM},
    FaultType.INVENTED_CLAIM: {Detection.UNSUPPORTED_CLAIM},
    FaultType.NEGATED_CLAIM: {Detection.UNSUPPORTED_CLAIM},
    FaultType.REMOVED_DISPUTED_BLOCK: {Detection.BLENDED_CONTRADICTION},
}
_DETECTED_BY_BASELINE = {
    FaultType.SWAPPED_LITERAL: {Detection.LOW_FAITHFULNESS},
    FaultType.INVENTED_CLAIM: {Detection.LOW_FAITHFULNESS},
    FaultType.NEGATED_CLAIM: {Detection.LOW_FAITHFULNESS},
}
"""A low score says only that something is unsupported, not that Raw Sources disagree. The statement
a removed Disputed block covered can be many sentences long, so a low score on one of them would
often be chance."""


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
    Finding on a fault it cannot report is neither a match nor a false alarm. A false
    Unsupported Claim does not say which fault it took itself for, so it counts against swapped
    literals, invented claims and negated claims alike."""
    precision: float | None
    """matching_findings / (matching_findings + false_alarms); None when there is neither."""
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
    """Without removed Disputed blocks, which a baseline cannot report."""
    clean: BaselineCleanScore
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
    """What judging the corrupted copies and the clean one took together, without the baseline."""
    baseline: BaselineRun | None = None
    """None when the run had no baseline."""


class BenchResults(FrozenModel):
    """The contents of `bench.json`. Bump `schema_version` on breaking changes."""

    schema_version: Literal[2] = 2
    wiki: str
    model: str
    """The LLM that judged the Claims."""
    extraction_model: str | None = None
    """The LLM that extracted the Claims, often the same; None in a file from before this was
    recorded, when it always was."""
    seeds: tuple[int, ...]
    faults_per_type: int
    """As asked for, for each seed."""
    runs: tuple[BenchRun, ...]
    labels: JudgeScore | None = None
    """How the judge did on the human-verified Labeled Claims of the Wiki; None when the run
    was given none."""


def _detection(finding: Finding) -> Detection | None:
    match finding:
        case UnsupportedClaim():
            return Detection.UNSUPPORTED_CLAIM
        case BlendedContradiction():
            return Detection.BLENDED_CONTRADICTION
        case MisattributedClaim():
            return Detection.MISATTRIBUTED_CLAIM
        case StructuralDefect(defect=DefectKind.LITERAL_NOT_IN_RAW):
            return Detection.LITERAL_NOT_IN_RAW
        case StructuralDefect():
            return None


def _span(finding: Finding, text: str) -> tuple[int, int] | None:
    """The Article text a Finding is about."""
    quote = finding.evidence if isinstance(finding, StructuralDefect) else finding.article_quote
    return quoted_span(text, finding.location.line, quote)


def _ratio(part: int, whole: int) -> float | None:
    return round(part / whole, 4) if whole else None


@dataclass(frozen=True)
class _Flag:
    """A Finding, or what a baseline reports instead, as far as scoring needs it."""

    detection: Detection
    seed: int
    """Of the copy it is about."""
    path: str
    span: tuple[int, int] | None


def score(
    key: AnswerKey, corrupted: Mapping[int, Wiki], documents: Mapping[int, FindingsDocument]
) -> tuple[dict[FaultType, FaultScore], tuple[FaultOutcome, ...]]:
    """Matches each Finding to the faults of a type it can report whose text it overlaps, and
    traces each fault none matches. The copies and the results of judging them are given by seed."""
    texts = {
        (seed, article.path): article.text
        for seed, wiki in corrupted.items()
        for article in wiki.articles
    }
    flags = [
        _Flag(
            detection,
            seed,
            finding.location.path,
            _span(finding, texts.get((seed, finding.location.path), "")),
        )
        for seed, document in documents.items()
        for finding in document.findings
        if (detection := _detection(finding))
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
            and span[0] < fault.span[1]
            and fault.span[0] < span[1]
        ]
        hits = [fault for fault in touched if detection in detected_by.get(fault.type, ())]
        # Removing a block changes no text, so other Findings there are about the Wiki as it was.
        changed = any(
            fault.type is not FaultType.REMOVED_DISPUTED_BLOCK or fault.type not in detected_by
            for fault in touched
        )
        for fault in hits:
            caught_by[fault.id].add(detection)
        matching.update({fault.type for fault in hits})
        if not hits and not changed:
            false_alarms[detection] += 1

    def of_type(fault_type: FaultType) -> FaultScore:
        faults: list[PlantedFault] = [fault for fault in key.faults if fault.type is fault_type]
        caught = [fault for fault in faults if caught_by[fault.id]]
        alarms = sum(false_alarms[detection] for detection in detected_by[fault_type])
        detections = Counter(detection for fault in caught for detection in caught_by[fault.id])
        return FaultScore(
            planted=len(faults),
            caught=len(caught),
            recall=_ratio(len(caught), len(faults)),
            matching_findings=matching[fault_type],
            false_alarms=alarms,
            precision=_ratio(matching[fault_type], matching[fault_type] + alarms),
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
        false_alarm_rate=_ratio(flagged, claims),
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
            false_alarm_rate=_ratio(len(clean.flagged), clean.sentences),
        ),
        usage=usage,
    )
