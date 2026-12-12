"""Plants known faults and scores the evaluator against them."""

from llm_wiki_eval.bench.answer_key import AnswerKey, FaultType, PlantedFault
from llm_wiki_eval.bench.baseline import (
    Baseline,
    BaselineResult,
    expected_baseline_calls,
    run_baseline,
)
from llm_wiki_eval.bench.compare import (
    SIGNIFICANCE,
    Change,
    ComparisonError,
    RunComparison,
    compare_results,
    read_results,
)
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
from llm_wiki_eval.bench.misses import LostAt
from llm_wiki_eval.bench.ragas import ragas_baseline
from llm_wiki_eval.bench.score import (
    BaselineRun,
    BenchResults,
    BenchRun,
    CleanScore,
    Detection,
    FaultOutcome,
    FaultScore,
    score,
    score_baseline,
    score_clean,
)

__all__ = [
    "SIGNIFICANCE",
    "AnswerKey",
    "Baseline",
    "BaselineResult",
    "BaselineRun",
    "BenchResults",
    "BenchRun",
    "Change",
    "CleanScore",
    "ComparisonError",
    "Corruption",
    "Detection",
    "FaultOutcome",
    "FaultScore",
    "FaultType",
    "InvalidLabelsError",
    "LabelsDocument",
    "LabelsSummary",
    "LostAt",
    "PlantedFault",
    "RunComparison",
    "compare_results",
    "copy_wiki",
    "expected_baseline_calls",
    "plant",
    "ragas_baseline",
    "read_labels",
    "read_results",
    "run_baseline",
    "score",
    "score_baseline",
    "score_clean",
    "summarize_labels",
    "unverified_labels",
]
