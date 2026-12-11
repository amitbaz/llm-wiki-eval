from pathlib import Path
from typing import Protocol

from llm_wiki_eval.core import FrozenModel


class Passage(FrozenModel):
    """The text of one Raw Source that a Claim is judged against."""

    raw_source: str
    """Relative to the Wiki root."""
    text: str
    whole: bool
    """The passage is the whole Raw Source."""


class IndexProgress(Protocol):
    """Told when Raw Sources are indexed for search, which can take a while for large Wikis."""

    def indexing_started(self, raw_sources: int, cache_dir: Path) -> None: ...

    def embedding_started(self, chunks: int) -> None:
        """Told while indexing, unless the cache already has every embedding."""
        ...

    def indexing_done(self, raw_sources: int, indexed: int) -> None:
        """`indexed` counts the Raw Sources that were new or changed; the rest came from cache."""
        ...


class Retriever(Protocol):
    """`query` is a Claim, or words to find passages on it."""

    def retrieve(self, query: str, linked: tuple[str, ...]) -> tuple[Passage, ...]:
        """One passage per linked Raw Source, given by path from the Wiki root, in that order."""
        ...

    def search(self, query: str, excluded: tuple[str, ...]) -> tuple[Passage, ...]:
        """One passage for each of the few best-matching Raw Sources of the Wiki, best first,
        leaving out those `excluded`. Empty when none shares a word with the query."""
        ...
