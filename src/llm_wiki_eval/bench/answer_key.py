"""The Answer Key: the Planted Faults of one Benchmark run and where they are."""

from enum import StrEnum
from typing import Literal

from llm_wiki_eval.core import FrozenModel, Location


class FaultType(StrEnum):
    SWAPPED_LITERAL = "swapped_literal"
    INVENTED_CLAIM = "invented_claim"
    NEGATED_CLAIM = "negated_claim"
    REMOVED_DISPUTED_BLOCK = "removed_disputed_block"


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
    statement a removed Disputed block annotated."""
    original: str
    """The text the fault replaced; empty for an invented claim."""
    planted: str
    """The text put in its place; empty for a removed Disputed block."""
    sentence: str
    """The corrupted sentence, or the statement left without its Disputed block."""


class AnswerKey(FrozenModel):
    """The contents of `answer-key.json`. Bump `schema_version` on breaking changes."""

    schema_version: Literal[2] = 2
    wiki: str
    seeds: tuple[int, ...]
    faults_per_type: int
    """As asked for, for each seed; a type has fewer faults when the Wiki has fewer places for
    it."""
    faults: tuple[PlantedFault, ...]
