"""Judges a Claim against Raw Source passages. The only module that imports DeepEval.

DeepEval's `FaithfulnessMetric` is driven through its private hooks (docs/adr/0002): our Claim and
passage are set as its `claims` and `truths`, then `_generate_verdicts` asks for its native
three-way verdict, skipping its own claim and truths extraction. The DeepEval version is pinned;
tests/test_judge_contract.py fails if an upgrade breaks these hooks.

`ComparisonJudge` judges Comparative Claims against several Raw Sources together, without DeepEval
(docs/adr/0005).
"""

import os

# Before DeepEval is imported, which reads them once. Set in the environment to override.
os.environ.setdefault("DEEPEVAL_TELEMETRY_OPT_OUT", "1")
# DeepEval otherwise loads `.env` files from the working directory into the environment.
os.environ.setdefault("DEEPEVAL_DISABLE_DOTENV", "1")

from typing import Any

from deepeval.metrics import FaithfulnessMetric  # pyright: ignore[reportMissingTypeStubs]
from deepeval.models import DeepEvalBaseLLM  # pyright: ignore[reportMissingTypeStubs]
from pydantic import BaseModel

from llm_wiki_eval.core import LLM, BrokenAnswerError, NotJudgedReason, Verdict
from llm_wiki_eval.judge.comparison import COMPARE_PROMPT_CHARS, ComparisonJudge
from llm_wiki_eval.judge.judgment import Judgment

__all__ = [
    "COMPARE_PROMPT_CHARS",
    "JUDGE_PROMPT_CHARS",
    "ComparisonJudge",
    "Judge",
    "JudgeError",
    "Judgment",
]

_VERDICTS = {
    "yes": Verdict.SUPPORTED,
    "no": Verdict.CONTRADICTED,
    "borderline": Verdict.NOT_FOUND,
}
JUDGE_PROMPT_CHARS = 1369
"""DeepEval's verdict prompt without the Claim and passage, for cost estimates.

tests/test_cost_guard.py fails if a DeepEval upgrade moves it by more than a tenth.
"""
_SUPPORTED_REASON = "The passage supports the Claim."
"""DeepEval asks for no reason when a Claim is supported; a Verdict always carries one."""


class JudgeError(Exception):
    """DeepEval did not drive the judge as expected."""


class _DeepEvalModel(DeepEvalBaseLLM):  # pyright: ignore[reportUntypedBaseClass]
    """Hands DeepEval's prompts to our LLM; DeepEval calls this its custom-model hook."""

    def __init__(self, llm: LLM) -> None:
        self._llm = llm
        super().__init__(llm.name)  # pyright: ignore[reportUnknownMemberType]

    def load_model(self, *args: Any, **kwargs: Any) -> "_DeepEvalModel":
        return self

    def generate(self, prompt: str, schema: type[BaseModel] | None = None) -> Any:
        if schema is None:
            raise JudgeError("DeepEval asked for an answer without a schema")
        return self._llm.generate(prompt, schema)

    async def a_generate(self, prompt: str, schema: type[BaseModel] | None = None) -> Any:
        return self.generate(prompt, schema)

    def get_model_name(self, *args: Any, **kwargs: Any) -> str:
        return self._llm.name


class Judge:
    """Gives a Verdict, with its reason, on a Claim against a passage."""

    def __init__(self, llm: LLM) -> None:
        self._model = _DeepEvalModel(llm)

    def judge(self, claim: str, passage: str) -> Judgment:
        """The Verdict on one Claim against one passage of a Raw Source."""
        metric = FaithfulnessMetric(model=self._model, async_mode=False, include_reason=False)
        metric.claims = [claim]
        metric.truths = [passage]
        verdicts: list[Any] = metric._generate_verdicts(False)  # pyright: ignore[reportPrivateUsage, reportUnknownMemberType]
        if len(verdicts) != 1:
            raise BrokenAnswerError(NotJudgedReason.UNREADABLE_ANSWER)
        answer = str(verdicts[0].verdict)
        if answer not in _VERDICTS:
            raise BrokenAnswerError(NotJudgedReason.UNREADABLE_ANSWER)
        reason: str | None = verdicts[0].reason
        return Judgment(verdict=_VERDICTS[answer], reason=reason or _SUPPORTED_REASON)
