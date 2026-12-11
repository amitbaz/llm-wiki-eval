from typing import Protocol

from llm_wiki_eval.core import FrozenModel


class Passage(FrozenModel):
    """The text of one linked Raw Source that a Claim is judged against."""

    raw_source: str
    """Relative to the Wiki root."""
    text: str
    """Empty when no part of the Raw Source matched the Claim."""
    whole: bool
    """The passage is the whole Raw Source."""


class Retriever(Protocol):
    def retrieve(self, claim: str, linked: tuple[str, ...]) -> tuple[Passage, ...]:
        """One passage per linked Raw Source, given by path from the Wiki root, in that order."""
        ...
