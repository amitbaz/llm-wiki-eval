"""The Answer Key: the Planted Faults of one Benchmark run and where they are."""

from enum import StrEnum
from typing import Literal

from llm_wiki_eval.core import FrozenModel, Location, ProducedBy


class FaultType(StrEnum):
    SWAPPED_LITERAL = "swapped_literal"
    INVENTED_CLAIM = "invented_claim"
    NEGATED_CLAIM = "negated_claim"
    BLENDED_CONTRADICTION = "blended_contradiction"


class PlantedFault(FrozenModel):
    id: int
    """Unique over all seeds of the run."""
    seed: int
    """The seed it was planted from. Each seed has its own corrupted copy."""
    type: FaultType
    location: Location
    """In its seed's corrupted copy."""
    span: tuple[int, int]
    """Start and end character of the fault in the corrupted Article: the changed words, or the
    added sentence."""
    original: str
    """The text the fault replaced; empty for an added sentence."""
    planted: str
    """The text put in its place: new words, or a whole invented or contradicted sentence."""
    sentence: str
    """The corrupted or added sentence."""


class AnswerKey(FrozenModel):
    """The contents of `answer-key.json`. Bump `schema_version` when the format changes."""

    schema_version: Literal[3] = 3
    produced_by: ProducedBy | None = None
    """Set when the file is written. The key is made before the run starts, and the same key must
    lead to the same checkpoints."""
    wiki: str
    seeds: tuple[int, ...]
    faults_per_type: int
    """As asked for, for each seed; a type has fewer faults when the Wiki has fewer places for
    it. Blended contradictions do not follow it: their file is planted once, in full."""
    faults: tuple[PlantedFault, ...]
