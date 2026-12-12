import threading
from collections.abc import Callable, Sequence
from dataclasses import dataclass
from typing import Protocol

from pydantic import BaseModel


@dataclass(frozen=True)
class LLMCall:
    """The tokens of one call to the LLM, made or expected."""

    input_tokens: int
    """All of them, those written to the provider's prompt cache or read from it included."""
    output_tokens: int
    cache_write_tokens: int = 0
    cache_read_tokens: int = 0


class CallLog(threading.local):
    """The calls an LLM made, each thread seeing only its own: so that work done at the same time on
    several threads can each tell which calls it made."""

    def __init__(self) -> None:
        self.calls: list[LLMCall] = []


class LLM(Protocol):
    """A language model that answers a prompt with an instance of a schema. Several threads may ask
    it at once."""

    @property
    def name(self) -> str:
        """The provider's model ID, recorded in `findings.json`."""
        ...

    @property
    def calls_made(self) -> tuple[LLMCall, ...]:
        """Every call that the thread asking for them has made so far, in order, with the tokens the
        provider counted."""
        ...

    def generate[T: BaseModel](self, prompt: str, schema: type[T], *, shared: str = "") -> T:
        """`shared` is the start of the prompt, up to where it differs from that of other calls.

        The provider may cache it, which costs a little more the first time and much less after.
        Raises `BrokenAnswerError` for an answer that is cut off, refused or not in the schema, and
        for a prompt that is too long. Any other error means that no question can be answered
        now."""
        ...


class Embedder(Protocol):
    """Turns texts into vectors that are close when the texts mean similar things."""

    @property
    def name(self) -> str:
        """The embedding model's ID. Vectors are only compared with others of the same model."""
        ...

    def embed(self, texts: Sequence[str]) -> list[list[float]]:
        """One vector per text, in order."""
        ...


@dataclass(frozen=True)
class Providers:
    """The models a run uses, injected at the entry point."""

    llm: LLM
    """Judges Claims, and extracts them too unless there is an `extraction_llm`."""
    embedder: Embedder
    extraction_llm: LLM | None = None
    require_ready: Callable[[], None] = lambda: None
    """Raises an error when no call can be made, such as for want of an API key. Asked once a run is
    sure to make LLM calls, before it does any work."""

    @property
    def extractor(self) -> LLM:
        """The LLM that extracts Claims."""
        return self.extraction_llm or self.llm
