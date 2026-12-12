"""Plants known faults and scores the evaluator against them."""

from llm_wiki_eval.bench.answer_key import AnswerKey, FaultType, PlantedFault
from llm_wiki_eval.bench.baseline import (
    Baseline,
    BaselineResult,
    expected_baseline_calls,
    run_baseline,
)
from llm_wiki_eval.bench.copy import copy_wiki
from llm_wiki_eval.bench.inject import Corruption, plant
from llm_wiki_eval.bench.judge_score import (
    JudgeCase,
    JudgeResults,
    JudgeScore,
    expected_judge_calls,
    judge_cases,
    labeled_cases,
    score_judge,
)
from llm_wiki_eval.bench.labels import (
    InvalidLabelsError,
    LabelsDocument,
    LabelsSummary,
    read_labels,
    summarize_labels,
    unverified_labels,
)
from llm_wiki_eval.bench.ragas import ragas_baseline
from llm_wiki_eval.bench.score import (
    BaselineRun,
    BenchResults,
    BenchRun,
    CleanScore,
    Detection,
    FaultScore,
    score,
    score_baseline,
    score_clean,
)

__all__ = [
    "AnswerKey",
    "Baseline",
    "BaselineResult",
    "BaselineRun",
    "BenchResults",
    "BenchRun",
    "CleanScore",
    "Corruption",
    "Detection",
    "FaultScore",
    "FaultType",
    "InvalidLabelsError",
    "JudgeCase",
    "JudgeResults",
    "JudgeScore",
    "LabelsDocument",
    "LabelsSummary",
    "PlantedFault",
    "copy_wiki",
    "expected_baseline_calls",
    "expected_judge_calls",
    "judge_cases",
    "labeled_cases",
    "plant",
    "ragas_baseline",
    "read_labels",
    "run_baseline",
    "score",
    "score_baseline",
    "score_clean",
    "score_judge",
    "summarize_labels",
    "unverified_labels",
]
