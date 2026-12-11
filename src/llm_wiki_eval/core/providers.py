from dataclasses import dataclass
from typing import Protocol

from pydantic import BaseModel


class LLM(Protocol):
    """A language model that answers a prompt with an instance of a schema."""

    @property
    def name(self) -> str:
        """The provider's model ID, recorded in `findings.json`."""
        ...

    def generate[T: BaseModel](self, prompt: str, schema: type[T]) -> T: ...


@dataclass(frozen=True)
class Providers:
    """Everything that calls out of the process, injected at the entry point."""

    llm: LLM
