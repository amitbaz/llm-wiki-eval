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
from llm_wiki_eval.bench.contradictions import (
    ContradictionsDocument,
    InvalidContradictionsError,
    read_contradictions,
    unverified_contradictions,
)
from llm_wiki_eval.bench.copy import copy_wiki
from llm_wiki_eval.bench.entries import InvalidEntriesError
from llm_wiki_eval.bench.inject import Corruption, plant
from llm_wiki_eval.bench.judge_report import (
    JUDGE_REPORT,
    agent_labels_line,
    describe_judge_score,
    percent,
    render_judge_results,
)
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
    SPOT_CHECK_MAX_REJECTED,
    SPOT_CHECK_SAMPLE_SIZE,
    InvalidLabelsError,
    LabelCounts,
    LabelsDocument,
    SpotCheckStatus,
    count_labels,
    next_sample,
    read_labels,
    spot_check_pool,
    spot_check_round_due,
    spot_check_status,
    unverified_labels,
)
from llm_wiki_eval.bench.misses import LostAt
from llm_wiki_eval.bench.ragas import ragas_baseline
from llm_wiki_eval.bench.ragtruth import InvalidSelectionError, ragtruth_cases, read_selection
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
from llm_wiki_eval.bench.summary import BenchSummary, summarize

__all__ = [
    "JUDGE_REPORT",
    "SIGNIFICANCE",
    "SPOT_CHECK_MAX_REJECTED",
    "SPOT_CHECK_SAMPLE_SIZE",
    "AnswerKey",
    "Baseline",
    "BaselineResult",
    "BaselineRun",
    "BenchResults",
    "BenchRun",
    "BenchSummary",
    "Change",
    "CleanScore",
    "ComparisonError",
    "ContradictionsDocument",
    "Corruption",
    "Detection",
    "FaultOutcome",
    "FaultScore",
    "FaultType",
    "InvalidContradictionsError",
    "InvalidEntriesError",
    "InvalidLabelsError",
    "InvalidSelectionError",
    "JudgeCase",
    "JudgeResults",
    "JudgeScore",
    "LabelCounts",
    "LabelsDocument",
    "LostAt",
    "PlantedFault",
    "RunComparison",
    "SpotCheckStatus",
    "agent_labels_line",
    "compare_results",
    "copy_wiki",
    "count_labels",
    "describe_judge_score",
    "expected_baseline_calls",
    "expected_judge_calls",
    "judge_cases",
    "labeled_cases",
    "next_sample",
    "percent",
    "plant",
    "ragas_baseline",
    "ragtruth_cases",
    "read_contradictions",
    "read_labels",
    "read_results",
    "read_selection",
    "render_judge_results",
    "run_baseline",
    "score",
    "score_baseline",
    "score_clean",
    "score_judge",
    "spot_check_pool",
    "spot_check_round_due",
    "spot_check_status",
    "summarize",
    "unverified_contradictions",
    "unverified_labels",
]
