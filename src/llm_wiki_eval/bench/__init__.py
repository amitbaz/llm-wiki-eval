"""Plants known faults and scores the evaluator against them."""

from llm_wiki_eval.bench.answer_key import AnswerKey, FaultType, PlantedFault
from llm_wiki_eval.bench.copy import copy_wiki
from llm_wiki_eval.bench.inject import Corruption, plant
from llm_wiki_eval.bench.score import (
    BenchResults,
    BenchRun,
    CleanScore,
    Detection,
    FaultScore,
    score,
    score_clean,
)

__all__ = [
    "AnswerKey",
    "BenchResults",
    "BenchRun",
    "CleanScore",
    "Corruption",
    "Detection",
    "FaultScore",
    "FaultType",
    "PlantedFault",
    "copy_wiki",
    "plant",
    "score",
    "score_clean",
]
