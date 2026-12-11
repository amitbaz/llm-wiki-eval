"""A scripted stand-in for the LLM in the providers bundle.

It answers the way a real provider would: an instance of the requested schema. Which request it is
answering is read off the schema's fields and the prompt, as a model would.
"""

from dataclasses import dataclass, field
from typing import Any

from pydantic import BaseModel

from llm_wiki_eval.core import LLMCall

SUPPORTED, CONTRADICTED, NOT_FOUND = "yes", "no", "borderline"
"""The judge's answer for each Verdict, in the vocabulary of the DeepEval prompt it is sent."""


class InterruptedRunError(Exception):
    """Stands for whatever cuts a run short: a lost connection, a crash, Ctrl-C."""


@dataclass
class FakeLLM:
    claims: dict[str, list[tuple[str, str]]] = field(
        default_factory=dict[str, list[tuple[str, str]]]
    )
    """Text found only in one Article -> its (claim, article_quote) pairs."""
    verdicts: dict[tuple[str, str], tuple[str, str]] = field(
        default_factory=dict[tuple[str, str], tuple[str, str]]
    )
    """(claim, text found only in one Raw Source) -> (answer, reason). Unscripted: SUPPORTED."""
    requotes: dict[str, list[str]] = field(default_factory=dict[str, list[str]])
    """Claim -> the quotes given, in turn, when asked again for a verbatim quote."""
    queries: dict[str, str] = field(default_factory=dict[str, str])
    """Claim -> the search query given when asked to reformulate it. Unscripted: empty."""
    name: str = "fake-llm"
    calls: int = 0
    prompts: list[str] = field(default_factory=list[str])
    """Every prompt asked, in order."""
    fail_after: int | None = None
    """Answers this many calls, then raises `error`."""
    error: Exception = field(default_factory=InterruptedRunError)

    @property
    def calls_made(self) -> tuple[LLMCall, ...]:
        """A token a word of each prompt, and ten for each answer."""
        return tuple(LLMCall(len(prompt.split()), 10) for prompt in self.prompts)

    def generate[T: BaseModel](self, prompt: str, schema: type[T]) -> T:
        if self.fail_after is not None and self.calls >= self.fail_after:
            raise self.error
        self.calls += 1
        self.prompts.append(prompt)
        fields = schema.model_fields
        if "verdicts" in fields:
            return schema.model_validate({"verdicts": [self._verdict(prompt)]})
        if "claims" in fields:
            return schema.model_validate({"claims": self._claims(prompt)})
        if "article_quote" in fields:
            return schema.model_validate({"article_quote": self._requote(prompt)})
        if "query" in fields:
            found = (query for claim, query in self.queries.items() if claim in prompt)
            return schema.model_validate({"query": next(found, "")})
        raise AssertionError(f"unexpected request for {schema.__name__}")

    def _claims(self, prompt: str) -> list[dict[str, str]]:
        for marker, pairs in self.claims.items():
            if marker in prompt:
                return [{"claim": claim, "article_quote": quote} for claim, quote in pairs]
        return []

    def _verdict(self, prompt: str) -> dict[str, Any]:
        for (claim, marker), (answer, reason) in self.verdicts.items():
            if claim in prompt and marker in prompt:
                return {"verdict": answer, "reason": reason}
        return {"verdict": SUPPORTED}

    def _requote(self, prompt: str) -> str:
        for claim, quotes in self.requotes.items():
            if claim in prompt and quotes:
                return quotes.pop(0)
        return ""
