"""The real providers bundle. Tests inject their own at the entry point instead."""

import os
from collections.abc import Sequence
from dataclasses import dataclass
from typing import TYPE_CHECKING

import anthropic
from pydantic import BaseModel, ValidationError

from llm_wiki_eval.core import BrokenAnswerError, LLMCall, NotJudgedReason, Providers
from llm_wiki_eval.retrieval import default_cache_dir, prepare_models

if TYPE_CHECKING:
    from fastembed import TextEmbedding

DEFAULT_MODEL = "claude-haiku-5-5"
_MAX_TOKENS = 16_000


LONG_PROMPT_TOKENS = 100_000


@dataclass(frozen=True)
class Price:
    """USD per million tokens on the Anthropic API."""

    input: float
    output: float
    long_input: float | None = None
    long_output: float | None = None
    """Prices for a call with more than `LONG_PROMPT_TOKENS` input tokens, where they differ."""

    def cost(self, call: LLMCall) -> float:
        long = self.long_input is not None and call.input_tokens > LONG_PROMPT_TOKENS
        input_price = self.long_input if long and self.long_input is not None else self.input
        output_price = self.long_output if long and self.long_output is not None else self.output
        return (call.input_tokens * input_price + call.output_tokens * output_price) / 1_000_000


PRICES = {
    "claude-haiku-5-5": Price(input=0.10, output=0.50, long_input=0.50, long_output=2.50),
    "claude-sonnet-5-5": Price(input=2, output=10),
    "claude-opus-5-5": Price(input=4, output=20),
    "claude-fable-5-2": Price(input=8, output=40),
}
"""From https://platform.claude.com/docs/en/about-claude/pricing, December 2026."""

SECONDS_PER_CALL = 1.0
"""Rough time to first token of one call, for duration estimates."""
OUTPUT_TOKENS_PER_SECOND = 100
"""Rough output speed, for duration estimates."""


def cost_usd(calls: tuple[LLMCall, ...], model: str) -> float | None:
    """None when no price is on record for the model."""
    price = PRICES.get(model)
    return None if price is None else sum(price.cost(call) for call in calls)


def duration_seconds(calls: tuple[LLMCall, ...]) -> float:
    """Calls are made one after another."""
    return sum(SECONDS_PER_CALL + call.output_tokens / OUTPUT_TOKENS_PER_SECOND for call in calls)


class ProviderError(Exception):
    """A provider cannot be used at all, so the run cannot go on."""


_BROKEN_BY = {
    "max_tokens": NotJudgedReason.CUT_OFF_ANSWER,
    "model_context_window_exceeded": NotJudgedReason.CUT_OFF_ANSWER,
    "refusal": NotJudgedReason.REFUSED_ANSWER,
}
"""Stop reasons after which there is no whole answer to read."""


class AnthropicLLM:
    """A Claude model through the Anthropic API, with structured outputs."""

    def __init__(
        self, model: str = DEFAULT_MODEL, client: anthropic.Anthropic | None = None
    ) -> None:
        self._model = model
        self._client = client
        """Made at the first call unless given, so a dry run needs no API key."""
        self._calls: list[LLMCall] = []

    @property
    def calls_made(self) -> tuple[LLMCall, ...]:
        return tuple(self._calls)

    @property
    def name(self) -> str:
        return self._model

    def generate[T: BaseModel](self, prompt: str, schema: type[T]) -> T:
        if self._client is None:
            self._client = anthropic.Anthropic()
        # Not `messages.parse`: on a cut-off answer it raises before the tokens can be counted.
        message = self._client.messages.create(
            model=self._model,
            max_tokens=_MAX_TOKENS,
            messages=[{"role": "user", "content": prompt}],
            output_config={
                "format": {"type": "json_schema", "schema": anthropic.transform_schema(schema)}
            },
        )
        self._calls.append(LLMCall(message.usage.input_tokens, message.usage.output_tokens))
        if reason := _BROKEN_BY.get(message.stop_reason or ""):
            raise BrokenAnswerError(reason)
        text = "".join(block.text for block in message.content if block.type == "text")
        try:
            return schema.model_validate_json(text)
        except ValidationError as error:
            raise BrokenAnswerError(NotJudgedReason.UNREADABLE_ANSWER) from error


class LocalEmbedder:
    """A small embedding model run on the CPU. Only its files are downloaded, once; no text leaves
    the machine. They are kept in the user cache directory."""

    name = "BAAI/bge-small-en-v1.5"

    def __init__(self) -> None:
        self._model: TextEmbedding | None = None
        """Loaded at the first use, so a run that embeds nothing needs no model."""

    def embed(self, texts: Sequence[str]) -> list[list[float]]:
        if self._model is None:
            self._model = self._load()
        return [vector.tolist() for vector in self._model.embed(list(texts))]

    def _load(self) -> "TextEmbedding":
        # Before Hugging Face's library is imported, which reads it once.
        os.environ.setdefault("HF_HUB_DISABLE_TELEMETRY", "1")
        # Slow to import, so not for the commands that embed nothing.
        from fastembed import TextEmbedding

        models = prepare_models(default_cache_dir())
        try:
            return TextEmbedding(self.name, cache_dir=str(models), cuda=False)
        except Exception as error:  # fastembed lets through whatever the download raised
            raise ProviderError(
                f"cannot load the embedding model {self.name}, which is downloaded once to "
                f"{models}: {error} Check the connection, or judge without it: --full-context "
                "for eval, --retrieval full-context for bench."
            ) from error


def default_providers(model: str) -> Providers:
    """The Anthropic model of this ID, and the local embedder."""
    return Providers(llm=AnthropicLLM(model), embedder=LocalEmbedder())
