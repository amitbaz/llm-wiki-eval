"""The application entry points and the command line around them."""

from llm_wiki_eval.bench import InvalidContradictionsError, InvalidLabelsError
from llm_wiki_eval.cli.commands import (
    CheckError,
    bench,
    check,
    evaluate,
    judge_labels,
    validate_contradictions,
    validate_labels,
)
from llm_wiki_eval.cli.main import main

__all__ = [
    "CheckError",
    "InvalidContradictionsError",
    "InvalidLabelsError",
    "bench",
    "check",
    "evaluate",
    "judge_labels",
    "main",
    "validate_contradictions",
    "validate_labels",
]
