from functools import cached_property
from pathlib import Path
from threading import Lock

from llm_wiki_eval.retrieval.base import IndexProgress, Passage
from llm_wiki_eval.retrieval.chunks import chunk
from llm_wiki_eval.retrieval.keyword import KeywordIndex, index_file
from llm_wiki_eval.wiki import Wiki


class FullTextRetriever:
    """Full-context mode: each Raw Source is one passage, its whole text.

    Judging every Raw Source of a Wiki whole would cost too much, so a search picks the best by
    keyword. The index is made at the first search, so a run that needs none builds none.
    """

    def __init__(self, wiki: Wiki, cache_dir: Path, progress: IndexProgress) -> None:
        self._texts = {raw.path: raw.text for raw in wiki.raw_sources}
        self._root = wiki.root
        self._cache_dir = cache_dir
        self._progress = progress
        self._indexing = Lock()

    @property
    def _keywords(self) -> KeywordIndex:
        with self._indexing:
            return self._index

    @cached_property
    def _index(self) -> KeywordIndex:
        chunked = {path: chunk(text) for path, text in self._texts.items()}
        index = KeywordIndex(self._texts, chunked, index_file(self._cache_dir, self._root))
        self._progress.indexing_started(len(self._texts), self._cache_dir)
        self._progress.indexing_done(len(self._texts), index.sync())
        return index

    def retrieve(self, query: str, linked: tuple[str, ...]) -> tuple[Passage, ...]:
        return tuple(
            Passage(raw_source=path, text=self._texts[path], whole=True) for path in linked
        )

    def search(self, query: str, excluded: tuple[str, ...]) -> tuple[Passage, ...]:
        return self.retrieve(query, tuple(self._keywords.best_sources(query, excluded)))
