from dataclasses import dataclass
from typing import Protocol

from pydantic import BaseModel


@dataclass(frozen=True)
class LLMCall:
    """The tokens of one call to the LLM, made or expected."""

    input_tokens: int
    output_tokens: int


class LLM(Protocol):
    """A language model that answers a prompt with an instance of a schema."""

    @property
    def name(self) -> str:
        """The provider's model ID, recorded in `findings.json`."""
        ...

    @property
    def calls_made(self) -> tuple[LLMCall, ...]:
        """Every call made so far, in order, with the tokens the provider counted."""
        ...

    def generate[T: BaseModel](self, prompt: str, schema: type[T]) -> T: ...


@dataclass(frozen=True)
class Providers:
    """Everything that calls out of the process, injected at the entry point."""

    llm: LLM
