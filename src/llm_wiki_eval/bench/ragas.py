"""Ragas Faithfulness as a baseline. Ragas comes only with the `baselines` extra, so it is imported
by name, when first needed; nothing else may import it.

tests/test_ragas_contract.py runs it for real when the extra is installed.
"""

import importlib
import importlib.util
import math
import os
from collections.abc import Sequence
from typing import Any

from pydantic import BaseModel

from llm_wiki_eval.bench.baseline import Baseline
from llm_wiki_eval.core import LLM, LLMCall

_CHARS_PER_TOKEN = 4
_STATEMENTS_PROMPT_CHARS = 1691
"""Ragas's prompt that breaks an answer into statements, without the question and answer."""
_VERDICTS_PROMPT_CHARS = 3105
"""Ragas's prompt that judges statements, without the statements and contexts."""
_STATEMENTS_TOKENS = 60
_VERDICTS_TOKENS = 120
"""Rough output for one sentence, which often holds more than one statement."""


def ragas_baseline(llm: LLM) -> Baseline | None:
    """Ragas asking this LLM; None when it is not installed."""
    if importlib.util.find_spec("ragas") is None:
        return None
    return _RagasFaithfulness(llm)


class _RagasFaithfulness:
    name = "Ragas"

    def __init__(self, llm: LLM) -> None:
        # Before Ragas is imported. Set in the environment to override.
        os.environ.setdefault("RAGAS_DO_NOT_TRACK", "true")
        base: Any = importlib.import_module("ragas.llms.base").InstructorBaseRagasLLM
        metric: Any = importlib.import_module("ragas.metrics.collections").Faithfulness

        class Model(base):
            """Hands Ragas's prompts to our LLM, so both are measured with the same model."""

            def generate(self, prompt: str, response_model: type[BaseModel]) -> BaseModel:
                return llm.generate(prompt, response_model)

            async def agenerate(self, prompt: str, response_model: type[BaseModel]) -> BaseModel:
                return llm.generate(prompt, response_model)

        self._metric = metric(llm=Model())

    def faithfulness(self, question: str, answer: str, contexts: Sequence[str]) -> float | None:
        result = self._metric.score(
            user_input=question, response=answer, retrieved_contexts=list(contexts)
        )
        value = float(result.value)
        return None if math.isnan(value) else value

    def expected_calls(self, answer_chars: int, context_chars: int) -> tuple[LLMCall, ...]:
        def tokens(chars: int) -> int:
            return math.ceil(chars / _CHARS_PER_TOKEN)

        return (
            LLMCall(tokens(_STATEMENTS_PROMPT_CHARS + answer_chars), _STATEMENTS_TOKENS),
            LLMCall(
                tokens(_VERDICTS_PROMPT_CHARS + answer_chars + context_chars), _VERDICTS_TOKENS
            ),
        )
