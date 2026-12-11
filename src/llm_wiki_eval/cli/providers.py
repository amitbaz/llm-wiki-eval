"""The real providers bundle. Tests inject their own at the entry point instead."""

import anthropic
from pydantic import BaseModel

from llm_wiki_eval.core import Providers

DEFAULT_MODEL = "claude-haiku-5-5"
_MAX_TOKENS = 16_000


class ProviderError(Exception):
    """The provider answered, but not with what was asked for."""


class AnthropicLLM:
    """A Claude model through the Anthropic API, with structured outputs."""

    def __init__(self, model: str = DEFAULT_MODEL) -> None:
        self._model = model
        self._client = anthropic.Anthropic()

    @property
    def name(self) -> str:
        return self._model

    def generate[T: BaseModel](self, prompt: str, schema: type[T]) -> T:
        message = self._client.messages.parse(
            model=self._model,
            max_tokens=_MAX_TOKENS,
            messages=[{"role": "user", "content": prompt}],
            output_format=schema,
        )
        if message.parsed_output is None:
            raise ProviderError(
                f"{self._model} gave no {schema.__name__} (stop reason: {message.stop_reason})"
            )
        return message.parsed_output


def anthropic_providers(model: str) -> Providers:
    return Providers(llm=AnthropicLLM(model))
