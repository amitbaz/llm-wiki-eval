"""The real providers bundle. Tests inject their own at the entry point instead."""

import os
import random
import re
import threading
import time
from collections.abc import Sequence
from contextlib import suppress
from dataclasses import dataclass
from typing import TYPE_CHECKING

import anthropic
from anthropic.types import Message, MessageParam, OutputConfigParam, TextBlockParam
from pydantic import BaseModel, ValidationError

from llm_wiki_eval.checks import Estimate
from llm_wiki_eval.core import BrokenAnswerError, CallLog, LLMCall, NotJudgedReason, Providers
from llm_wiki_eval.retrieval import default_cache_dir, prepare_models

if TYPE_CHECKING:
    from fastembed import TextEmbedding

DEFAULT_MODEL = "claude-haiku-5-5"
_MAX_TOKENS = 16_000
"""Of an answer and the thinking before it, which the model does not show."""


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


def _most_tokens(model: str) -> int:
    """The highest `max_tokens` to ask this model for. More than it allows is an error.

    From https://platform.claude.com/docs/en/models/overview, December 2026: 128K for every model
    with a price here, and 64K for older ones."""
    return 128_000 if model in PRICES else 64_000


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


def duration_seconds(estimate: Estimate) -> float:
    """As many calls as allowed are taken to be made at once. Claims are judged once they are
    extracted, and neither can take less time than its longest call."""
    total = 0.0
    for calls in (estimate.extraction_calls, estimate.judging_calls):
        seconds = [
            SECONDS_PER_CALL + call.output_tokens / OUTPUT_TOKENS_PER_SECOND for call in calls
        ]
        total += max(sum(seconds) / estimate.concurrency, max(seconds, default=0))
    return total


class ProviderError(Exception):
    """A provider cannot be used at all, so the run cannot go on."""


class NoCredentialsError(ProviderError):
    """No LLM call can be made, so the run does not start."""


_BUSY_WAITS = (1, 2, 4, 8, 15, 30, 45, 60, 60, 60)
"""Seconds to wait before each retry while the API is overloaded or over the account's rate limit,
unless it says how long. Both pass in minutes; after about five, the run stops."""
_ERROR_WAITS = (0.5, 1)
"""The same after a lost connection or an error of the API, which are not likely to pass."""
_LONGEST_WAIT = 300
"""Not worth it to wait for longer, even if the API says so."""


_STATUS_OF = {"rate_limit_error": 429, "overloaded_error": 529, "api_error": 500}
"""The status of an error that comes in the middle of a streamed answer, which began with a 200."""


def _wait_before_retry(error: anthropic.APIError, failures: int) -> float | None:
    """The seconds to wait after this many failures of one call; None to give up."""
    asked: float | None = None
    waits: tuple[float, ...] = _ERROR_WAITS
    if isinstance(error, anthropic.APIStatusError):
        status, headers = error.status_code, error.response.headers
        if status == 200:
            status = _STATUS_OF.get(error.type or "", status)
        if status in (429, 529):
            waits = _BUSY_WAITS
        elif status < 500 and status not in (408, 409):
            return None
        if headers.get("x-should-retry") == "false":
            return None
        with suppress(ValueError):
            asked = float(headers.get("retry-after", ""))
    if failures > len(waits) or (asked or 0) > _LONGEST_WAIT:
        return None
    # A little more or less, so that calls that failed together do not come back together.
    return asked or waits[failures - 1] * random.uniform(0.8, 1.2)


_BROKEN_BY = {
    "max_tokens": NotJudgedReason.CUT_OFF_ANSWER,
    "model_context_window_exceeded": NotJudgedReason.CUT_OFF_ANSWER,
    "refusal": NotJudgedReason.REFUSED_ANSWER,
}
"""Stop reasons after which there is no whole answer to read."""


_TOO_LONG_RE = re.compile(r"prompt is too long|exceeds? context limit", re.IGNORECASE)
"""How the API words the one error 400 that is about a prompt's length."""


def _is_too_long(error: anthropic.APIError) -> bool:
    """Whether only this prompt was refused, for its length, and others can still be answered."""
    if not isinstance(error, anthropic.APIStatusError):
        return False
    return error.status_code == 413 or (
        error.status_code == 400 and _TOO_LONG_RE.search(str(error)) is not None
    )


def _content(prompt: str, shared: str) -> str | list[TextBlockParam]:
    """The prompt, its shared start marked to be cached. The API ignores the mark on a start too
    short to cache."""
    if not shared:
        return prompt
    return [
        {"type": "text", "text": shared, "cache_control": {"type": "ephemeral"}},
        {"type": "text", "text": prompt.removeprefix(shared)},
    ]


def _tokens(message: Message) -> LLMCall:
    usage = message.usage
    written = usage.cache_creation_input_tokens or 0
    read = usage.cache_read_input_tokens or 0
    return LLMCall(
        # The API's own count leaves out what was written or read.
        input_tokens=usage.input_tokens + written + read,
        output_tokens=usage.output_tokens,
        cache_write_tokens=written,
        cache_read_tokens=read,
    )


class AnthropicLLM:
    """A Claude model through the Anthropic API, with structured outputs."""

    def __init__(
        self, model: str = DEFAULT_MODEL, client: anthropic.Anthropic | None = None
    ) -> None:
        self._model = model
        self._client = client
        """Made at the first call unless given, so a dry run needs no API key."""
        self._making_client = threading.Lock()
        self._log = CallLog()

    @property
    def calls_made(self) -> tuple[LLMCall, ...]:
        return tuple(self._log.calls)

    @property
    def name(self) -> str:
        return self._model

    def require_credentials(self) -> None:
        """Raises `NoCredentialsError` when the SDK finds none, which it would only notice at the
        first call."""
        client = self._connected()
        headers = {name.lower() for name, value in client.default_headers.items() if value}
        if client.credentials is None and not headers & {"x-api-key", "authorization"}:
            raise NoCredentialsError(
                "no API key for Anthropic: set ANTHROPIC_API_KEY, then run the same command again"
            )

    def _connected(self) -> anthropic.Anthropic:
        with self._making_client:
            # One for all threads, which share its connections.
            self._client = self._client or anthropic.Anthropic()
            return self._client

    def generate[T: BaseModel](self, prompt: str, schema: type[T], *, shared: str = "") -> T:
        client = self._connected()
        message = self._ask(client, prompt, schema, shared, _MAX_TOKENS)
        if message.stop_reason == "max_tokens":
            # Only now, so that a model that repeats itself seldom gets to do so at length.
            message = self._ask(client, prompt, schema, shared, _most_tokens(self._model))
        if reason := _BROKEN_BY.get(message.stop_reason or ""):
            raise BrokenAnswerError(reason)
        text = "".join(block.text for block in message.content if block.type == "text")
        try:
            return schema.model_validate_json(text)
        except ValidationError as error:
            raise BrokenAnswerError(NotJudgedReason.UNREADABLE_ANSWER) from error

    def _ask(
        self,
        client: anthropic.Anthropic,
        prompt: str,
        schema: type[BaseModel],
        shared: str,
        max_tokens: int,
    ) -> Message:
        """One answer, its tokens counted.

        Retries here and not in the client, which gives up on a busy API within seconds."""
        # Not `messages.parse`: on a cut-off answer it raises before the tokens can be counted.
        messages = client.with_options(max_retries=0).messages
        question: list[MessageParam] = [{"role": "user", "content": _content(prompt, shared)}]
        output: OutputConfigParam = {
            "format": {"type": "json_schema", "schema": anthropic.transform_schema(schema)}
        }
        failures = 0
        while True:
            try:
                if max_tokens == _MAX_TOKENS:
                    message = messages.create(
                        model=self._model,
                        max_tokens=max_tokens,
                        messages=question,
                        output_config=output,
                    )
                else:
                    # The client refuses a limit that may take over 10 minutes, unless streamed.
                    with messages.stream(
                        model=self._model,
                        max_tokens=max_tokens,
                        messages=question,
                        output_config=output,
                    ) as stream:
                        message = stream.get_final_message()
            except anthropic.APIError as error:
                if _is_too_long(error):
                    raise BrokenAnswerError(NotJudgedReason.PROMPT_TOO_LONG) from error
                failures += 1
                wait = _wait_before_retry(error, failures)
                if wait is None:
                    raise
                time.sleep(wait)
            else:
                self._log.calls.append(_tokens(message))
                return message


class LocalEmbedder:
    """A small embedding model run on the CPU. Only its files are downloaded, once; no text leaves
    the machine. They are kept in the user cache directory."""

    name = "BAAI/bge-small-en-v1.5"

    def __init__(self) -> None:
        self._model: TextEmbedding | None = None
        """Loaded at the first use, so a run that embeds nothing needs no model."""
        self._embedding = threading.Lock()
        """It is loaded once, and already uses every core for one text."""

    def embed(self, texts: Sequence[str]) -> list[list[float]]:
        with self._embedding:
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
    llm = AnthropicLLM(model)
    return Providers(llm=llm, embedder=LocalEmbedder(), require_ready=llm.require_credentials)
