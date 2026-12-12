"""The real providers bundle. Tests inject their own at the entry point instead."""

import os
from collections.abc import Sequence
from dataclasses import dataclass
from typing import TYPE_CHECKING

import anthropic
from anthropic.types import TextBlockParam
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
    cache_write: float
    """Kept for 5 minutes after the last use."""
    cache_read: float
    long: "Price | None" = None
    """For a call with more than `LONG_PROMPT_TOKENS` input tokens, cached or not, if different."""

    def cost(self, call: LLMCall) -> float:
        if self.long and call.input_tokens > LONG_PROMPT_TOKENS:
            return self.long.cost(call)
        uncached = call.input_tokens - call.cache_write_tokens - call.cache_read_tokens
        return (
            uncached * self.input
            + call.cache_write_tokens * self.cache_write
            + call.cache_read_tokens * self.cache_read
            + call.output_tokens * self.output
        ) / 1_000_000


PRICES = {
    "claude-haiku-5-5": Price(
        input=0.10,
        output=0.50,
        cache_write=0.125,
        cache_read=0.01,
        long=Price(input=0.50, output=2.50, cache_write=0.625, cache_read=0.05),
    ),
    "claude-sonnet-5-5": Price(input=2, output=10, cache_write=2.50, cache_read=0.10),
    "claude-opus-5-5": Price(input=4, output=20, cache_write=5, cache_read=0.20),
    "claude-fable-5-2": Price(input=8, output=40, cache_write=10, cache_read=0.20),
}
"""From https://platform.claude.com/docs/en/about-claude/pricing and, for the cache,
https://platform.claude.com/docs/en/build-with-claude/prompt-caching, December 2026."""

SECONDS_PER_CALL = 0.7
"""Rough time to first token of one call, for duration estimates."""
OUTPUT_TOKENS_PER_SECOND = 200
"""Rough output speed, for duration estimates. Both fit the recorded runs of Claude Haiku."""


def cost_usd(calls: tuple[LLMCall, ...], model: str) -> float | None:
    """None when no price is on record for the model."""
    price = PRICES.get(model)
    return None if price is None else sum(price.cost(call) for call in calls)


@dataclass(frozen=True)
class Models:
    """The model IDs of a run."""

    judge: str
    extraction: str

    def __str__(self) -> str:
        if self.extraction == self.judge:
            return self.judge
        return f"{self.judge}, extracting with {self.extraction}"

    @property
    def without_price(self) -> tuple[str, ...]:
        return tuple(
            model for model in dict.fromkeys((self.judge, self.extraction)) if model not in PRICES
        )

    def cost_usd(
        self, *, extraction: tuple[LLMCall, ...], judging: tuple[LLMCall, ...]
    ) -> float | None:
        """Each model's calls at its own price; None when either has no price on record."""
        extracted, judged = cost_usd(extraction, self.extraction), cost_usd(judging, self.judge)
        return None if extracted is None or judged is None else extracted + judged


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


def _content(prompt: str, shared: str) -> str | list[TextBlockParam]:
    """The prompt, its shared start marked to be cached. The API ignores the mark on a start too
    short to cache."""
    if not shared:
        return prompt
    return [
        {"type": "text", "text": shared, "cache_control": {"type": "ephemeral"}},
        {"type": "text", "text": prompt.removeprefix(shared)},
    ]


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

    def generate[T: BaseModel](self, prompt: str, schema: type[T], *, shared: str = "") -> T:
        if self._client is None:
            self._client = anthropic.Anthropic()
        # Not `messages.parse`: on a cut-off answer it raises before the tokens can be counted.
        message = self._client.messages.create(
            model=self._model,
            max_tokens=_MAX_TOKENS,
            messages=[{"role": "user", "content": _content(prompt, shared)}],
            output_config={
                "format": {"type": "json_schema", "schema": anthropic.transform_schema(schema)}
            },
        )
        usage = message.usage
        written = usage.cache_creation_input_tokens or 0
        read = usage.cache_read_input_tokens or 0
        self._calls.append(
            LLMCall(
                # The API's own count leaves out what was written or read.
                input_tokens=usage.input_tokens + written + read,
                output_tokens=usage.output_tokens,
                cache_write_tokens=written,
                cache_read_tokens=read,
            )
        )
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
