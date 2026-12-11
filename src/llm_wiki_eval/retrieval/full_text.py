from collections.abc import Iterable

from llm_wiki_eval.retrieval.base import Passage
from llm_wiki_eval.wiki import RawSource


class FullTextRetriever:
    """Full-context mode: each linked Raw Source is one passage, its whole text."""

    def __init__(self, raw_sources: Iterable[RawSource]) -> None:
        self._texts = {raw.path: raw.text for raw in raw_sources}

    def retrieve(self, claim: str, linked: tuple[str, ...]) -> tuple[Passage, ...]:
        return tuple(
            Passage(raw_source=path, text=self._texts[path], whole=True) for path in linked
        )
