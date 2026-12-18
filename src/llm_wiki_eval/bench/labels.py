"""Labeled Claims: Verdicts an agent proposed and a human verified, with verbatim evidence."""

import random
from collections.abc import Iterator
from dataclasses import dataclass
from pathlib import Path
from typing import Annotated, Literal

from pydantic import Field, ValidationError

from llm_wiki_eval.bench.entries import (
    HUMAN,
    EntriesModel,
    Evidence,
    InvalidEntriesError,
    NonBlank,
    ProposedBy,
    evidence_problems,
    schema_problems,
)
from llm_wiki_eval.checks import linked_raw_sources
from llm_wiki_eval.core import FrozenModel, Verdict
from llm_wiki_eval.wiki import Wiki

SPOT_CHECK_SAMPLE_SIZE = 20
"""Sure labels a human checks in each round of the spot check; fewer when fewer remain unsampled."""
SPOT_CHECK_MAX_REJECTED = 2
"""The most of a round's sampled labels a human may reject for the spot check to pass; with more,
another round samples sure labels not sampled before."""


class InvalidLabelsError(InvalidEntriesError):
    """A labels file that cannot be trusted."""


class LabeledClaim(EntriesModel):
    claim: NonBlank
    article: str
    """Relative to the Wiki root."""
    article_quote: NonBlank
    comparative: bool
    """Whether this is a Comparative Claim."""
    verdict: Verdict
    """Over all the Article's linked Raw Sources: Supported when any supports the Claim, or for a
    Comparative Claim when they support it together."""
    reason: NonBlank
    evidence: tuple[Evidence, ...]
    """May be empty only for Not Found: there is no passage to quote."""
    proposed_by: ProposedBy
    verified_by: str | None
    """`human` once a human has checked the label; None until then."""
    unsure: NonBlank | None = None
    """Why the agent is unsure of the Verdict; None when it is sure. Schema version 2 only."""


class SpotCheckRound(EntriesModel):
    """One round of the spot check: sure labels sampled at random, and how many a human rejected."""

    sampled: Annotated[tuple[int, ...], Field(min_length=1)]
    """Positions in `labels` of the sampled sure labels."""
    rejected: Annotated[int, Field(ge=0)]


class SpotCheck(EntriesModel):
    """How a human spot-checked the agent's sure labels."""

    seed: int
    """Chooses the sample of each round."""
    rounds: tuple[SpotCheckRound, ...] = ()


class LabelsDocument(EntriesModel):
    """The contents of a labels file. Bump `schema_version` on breaking changes."""

    schema_version: Literal[1, 2]
    labels: Annotated[tuple[LabeledClaim, ...], Field(min_length=1)]
    spot_check: SpotCheck | None = None
    """Schema version 2 only."""


def read_labels(path: Path, wiki: Wiki) -> LabelsDocument:
    """The labels in a file, once its schema and every quote in it are checked against the Wiki."""
    try:
        document = LabelsDocument.model_validate_json(path.read_bytes(), strict=True)
    except ValidationError as error:
        raise InvalidLabelsError(schema_problems(error, "labels file")) from error
    problems: list[str] = []
    seen: dict[tuple[str, str], int] = {}
    for index, label in enumerate(document.labels):
        problems += [f"labels[{index}]: {problem}" for problem in _problems(label, wiki)]
        first = seen.setdefault((label.article, label.claim), index)
        if first != index:
            problems.append(
                f"labels[{index}]: the same Claim of {label.article} is already in labels[{first}]"
            )
    if document.schema_version == 1:
        problems += _version_1_problems(document)
    if document.spot_check:
        problems += _spot_check_problems(document.spot_check, document.labels)
    if problems:
        raise InvalidLabelsError(tuple(problems))
    return document


def unverified_labels(document: LabelsDocument) -> list[int]:
    """The positions of the labels no human has verified."""
    return [index for index, label in enumerate(document.labels) if label.verified_by != HUMAN]


@dataclass(frozen=True)
class SpotCheckStatus:
    """Whether the agent's labels in a file pass as Agent Labels."""

    missing: tuple[str, ...]
    """What keeps the spot check from passing, such as an unsure label no human verified; empty
    once it passes."""
    sampled: int
    """Sure labels sampled over all rounds."""
    rejected: int
    """Of those, how many a human rejected."""

    @property
    def passed(self) -> bool:
        return not self.missing


def spot_check_status(document: LabelsDocument) -> SpotCheckStatus:
    """The spot check passes when a human verified every unsure label, each round sampled
    `SPOT_CHECK_SAMPLE_SIZE` sure labels not sampled before (all that remained, if fewer), the
    latest round rejected at most `SPOT_CHECK_MAX_REJECTED`, and a human has since approved every
    label rejected in a round: a sampled label not verified by a human counts as rejected, and a
    label a person rejected never counts as an Agent Label. `document` comes from `read_labels`."""
    missing = [
        f"labels[{index}] is unsure and not verified by a human"
        for index, label in enumerate(document.labels)
        if label.unsure and label.verified_by != HUMAN
    ]
    rounds = document.spot_check.rounds if document.spot_check else ()
    remaining = len(_sure_labels(document))
    for number, each in enumerate(rounds, start=1):
        needed = min(SPOT_CHECK_SAMPLE_SIZE, remaining)
        if len(each.sampled) != needed:
            missing.append(f"round {number} sampled {len(each.sampled)} sure labels, not {needed}")
        remaining -= len(each.sampled)
        missing += [
            f"labels[{index}] was rejected in round {number} and not yet approved by a human"
            for index in each.sampled
            if document.labels[index].verified_by != HUMAN
        ]
    if document.spot_check is None:
        missing.append("no spot check")
    elif not rounds:
        if remaining:
            missing.append("no round sampled yet")
    elif rounds[-1].rejected > SPOT_CHECK_MAX_REJECTED:
        missing.append(
            f"round {len(rounds)} rejected {rounds[-1].rejected} of {len(rounds[-1].sampled)}, "
            f"more than {SPOT_CHECK_MAX_REJECTED}: sample another round"
        )
    return SpotCheckStatus(
        missing=tuple(missing),
        sampled=sum(len(each.sampled) for each in rounds),
        rejected=sum(each.rejected for each in rounds),
    )


def next_sample(document: LabelsDocument) -> tuple[int, ...]:
    """The positions of the sure labels the next round of the spot check samples, in order:
    `SPOT_CHECK_SAMPLE_SIZE` not sampled before, or all of them if fewer remain. The file's seed
    and earlier rounds choose them, so anyone can draw the same sample again."""
    if document.spot_check is None:
        raise ValueError("the labels file has no spot check, so no seed to sample with")
    rounds = document.spot_check.rounds
    sampled = {index for each in rounds for index in each.sampled}
    remaining = [index for index in _sure_labels(document) if index not in sampled]
    draw = random.Random(f"{document.spot_check.seed}/{len(rounds)}")
    return tuple(sorted(draw.sample(remaining, min(SPOT_CHECK_SAMPLE_SIZE, len(remaining)))))


class LabelCounts(FrozenModel):
    """Who checked the labels the judge was compared with."""

    labeled_claims: int
    """Labels a human verified."""
    agent_labels: int
    """Labels no human verified, accepted because the file's spot check passed."""
    spot_check_sampled: int | None
    """Sure labels a human spot-checked over all rounds; None when the file has no spot check."""
    spot_check_rejected: int | None
    """Of those, how many the human rejected; None when the file has no spot check."""


def count_labels(document: LabelsDocument) -> LabelCounts:
    """`document` comes from `read_labels`, and is accepted: its labels are all verified by a
    human, or its spot check passed."""
    agent_labels = len(unverified_labels(document))
    status = spot_check_status(document) if document.spot_check else None
    return LabelCounts(
        labeled_claims=len(document.labels) - agent_labels,
        agent_labels=agent_labels,
        spot_check_sampled=status.sampled if status else None,
        spot_check_rejected=status.rejected if status else None,
    )


def _sure_labels(document: LabelsDocument) -> list[int]:
    return [index for index, label in enumerate(document.labels) if not label.unsure]


def _problems(label: LabeledClaim, wiki: Wiki) -> Iterator[str]:
    if label.verdict is not Verdict.NOT_FOUND and not label.evidence:
        yield f"a {label.verdict.value} label needs an evidence quote"
    article = next((each for each in wiki.articles if each.path == label.article), None)
    if article is None:
        yield f"{label.article} is not an Article of the Wiki"
    elif label.article_quote not in article.text:
        yield f"article_quote is not verbatim in {label.article}: {label.article_quote!r}"
    if article and not linked_raw_sources(article, wiki):
        yield f"{label.article} links to no Raw Source, so the Claim cannot be judged"
    for index, evidence in enumerate(label.evidence):
        yield from evidence_problems(evidence, f"evidence[{index}]", article, wiki)


def _spot_check_problems(spot_check: SpotCheck, labels: tuple[LabeledClaim, ...]) -> Iterator[str]:
    sampled_before: set[int] = set()
    for number, each in enumerate(spot_check.rounds):
        field = f"spot_check.rounds[{number}]"
        if number and spot_check.rounds[number - 1].rejected <= SPOT_CHECK_MAX_REJECTED:
            yield (
                f"{field}: the round before rejected at most {SPOT_CHECK_MAX_REJECTED}, "
                "so it ended the spot check"
            )
        if len(each.sampled) > SPOT_CHECK_SAMPLE_SIZE:
            yield f"{field}.sampled: {len(each.sampled)} labels, more than {SPOT_CHECK_SAMPLE_SIZE}"
        for index in each.sampled:
            if not 0 <= index < len(labels):
                yield f"{field}.sampled: {index} is not a label"
            elif labels[index].unsure:
                yield f"{field}.sampled: labels[{index}] is unsure, so it cannot be sampled"
            elif index in sampled_before:
                yield f"{field}.sampled: labels[{index}] was sampled before"
            sampled_before.add(index)
        if each.rejected > len(each.sampled):
            yield f"{field}: {each.rejected} rejected of {len(each.sampled)} sampled"


def _version_1_problems(document: LabelsDocument) -> Iterator[str]:
    for index, label in enumerate(document.labels):
        if label.unsure is not None:
            yield f"labels[{index}].unsure: needs schema_version 2"
    if document.spot_check is not None:
        yield "spot_check: needs schema_version 2"
