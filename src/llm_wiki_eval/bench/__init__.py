"""Plants known faults and scores the evaluator against them."""

from llm_wiki_eval.bench.answer_key import AnswerKey, FaultType, PlantedFault
from llm_wiki_eval.bench.copy import copy_wiki
from llm_wiki_eval.bench.inject import Corruption, plant
from llm_wiki_eval.bench.labels import (
    InvalidLabelsError,
    LabelsDocument,
    LabelsSummary,
    read_labels,
    summarize_labels,
    unverified_labels,
)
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
    "InvalidLabelsError",
    "LabelsDocument",
    "LabelsSummary",
    "PlantedFault",
    "copy_wiki",
    "plant",
    "read_labels",
    "score",
    "score_clean",
    "summarize_labels",
    "unverified_labels",
]
