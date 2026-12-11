from collections.abc import Callable, Iterable
from functools import cache

from llm_wiki_eval.retrieval.base import Passage, Retriever
from llm_wiki_eval.wiki import RawSource


class FullTextRetriever:
    """Full-context mode: each Raw Source is one passage, its whole text.

    Judging every Raw Source of a Wiki whole would cost too much, so `ranked` gives the Retriever
    whose search picks which ones to; it is called at the first search, so a run that needs none
    builds no index.
    """

    def __init__(self, raw_sources: Iterable[RawSource], ranked: Callable[[], Retriever]) -> None:
        self._texts = {raw.path: raw.text for raw in raw_sources}
        self._ranked = cache(ranked)

    def retrieve(self, query: str, linked: tuple[str, ...]) -> tuple[Passage, ...]:
        return tuple(
            Passage(raw_source=path, text=self._texts[path], whole=True) for path in linked
        )

    def search(self, query: str, excluded: tuple[str, ...]) -> tuple[Passage, ...]:
        best = self._ranked().search(query, excluded)
        return self.retrieve(query, tuple(passage.raw_source for passage in best))
