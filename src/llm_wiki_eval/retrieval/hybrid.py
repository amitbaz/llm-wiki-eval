"""Hybrid search: the keyword and the vector ranking of a Raw Source's chunks, fused."""

import hashlib
from collections.abc import Callable, Iterable
from pathlib import Path

from llm_wiki_eval.core import Embedder
from llm_wiki_eval.retrieval.base import IndexProgress, Passage
from llm_wiki_eval.retrieval.cache import prepare_index
from llm_wiki_eval.retrieval.chunks import CHUNKER_VERSION, Chunked, chunk
from llm_wiki_eval.retrieval.keyword import KeywordIndex
from llm_wiki_eval.retrieval.vectors import VectorStore
from llm_wiki_eval.wiki import Wiki

TOP_K = 3
"""Chunks of each linked Raw Source a Claim is judged against, best first."""
_GAP = "[…]"
"""Marks text of the Raw Source left out of a passage."""
_RRF_K = 60
"""The usual constant of Reciprocal Rank Fusion: how little the first ranks stand out."""
_EMBEDDING_BATCH = 16
"""Chunks embedded, then saved, at a time, so an interrupted first run keeps what it embedded."""


def _fuse(rankings: Iterable[list[int]]) -> list[int]:
    """Reciprocal Rank Fusion: best first, each item scored by its rank in every ranking.

    Of items that score the same, the one from the earlier ranking goes first.
    """
    scores: dict[int, float] = {}
    for ranking in rankings:
        for rank, item in enumerate(ranking, start=1):
            scores[item] = scores.get(item, 0) + 1 / (_RRF_K + rank)
    return sorted(scores, key=lambda item: scores[item], reverse=True)


def _assemble(chunked: Chunked, best: Iterable[int]) -> str:
    """The lead, then the chosen chunks in document order, marking where text is left out."""
    parts = [chunked.lead] if chunked.lead else []
    previous = -1
    for ordinal in sorted(best):
        if ordinal != previous + 1:
            parts.append(_GAP)
        parts.append(chunked.chunks[ordinal])
        previous = ordinal
    if previous != len(chunked.chunks) - 1:
        parts.append(_GAP)
    return "\n\n".join(parts)


def largest_passage(text: str) -> int:
    """The most characters of a Raw Source with this text that a Claim is judged against.

    A Claim sharing no word with any chunk is judged against the whole text, which is larger.
    """
    chunked = chunk(text)
    if len(chunked.chunks) <= TOP_K:
        return len(text)
    by_size = sorted(
        range(len(chunked.chunks)), key=lambda ordinal: len(chunked.chunks[ordinal]), reverse=True
    )
    return len(_assemble(chunked, by_size[:TOP_K]))


class HybridRetriever:
    """Finds the lead and best chunks of each linked Raw Source for a Claim.

    Keyword search finds exact terms, such as package names; vector search finds paraphrases. Each
    proposes its `TOP_K` chunks. The best of each is given, then the best of both fused, `TOP_K` in
    all.

    A Raw Source of at most `TOP_K` chunks, or with no chunk sharing a word with the Claim, is
    given whole: a retrieval miss must not pass for an Unsupported Claim. Vector search cannot
    tell a miss, since some chunk is always the nearest.
    """

    def __init__(
        self,
        wiki: Wiki,
        linked: Iterable[str],
        embedder: Embedder,
        vectors: VectorStore,
        cache_dir: Path,
        progress: IndexProgress,
    ) -> None:
        """Raw Sources are embedded now if among `linked`, else when first searched: embedding is
        by far the slowest part. The keyword index is kept in `cache_dir`."""
        self._texts = {raw.path: raw.text for raw in wiki.raw_sources}
        self._chunked = {path: chunk(text) for path, text in self._texts.items()}
        self._embedder = embedder
        self._vectors = vectors
        wiki_key = hashlib.sha256(str(wiki.root.resolve()).encode()).hexdigest()[:16]
        self._keywords = KeywordIndex(
            self._texts, self._chunked, prepare_index(cache_dir, wiki_key)
        )
        progress.indexing_started(len(self._texts), cache_dir)
        indexed = self._keywords.sync()
        self._embed(
            [
                text
                for path in dict.fromkeys(linked)
                if self._is_long(path)
                for text in self._chunked[path].chunks
            ],
            started=progress.embedding_started,
        )
        progress.indexing_done(len(self._texts), indexed)

    def _key(self, text: str) -> str:
        return hashlib.sha256(
            f"{CHUNKER_VERSION}\0{self._embedder.name}\0{text}".encode()
        ).hexdigest()

    def _is_long(self, path: str) -> bool:
        """Whether passages are chosen from the Raw Source; otherwise it is given whole."""
        return len(self._chunked[path].chunks) > TOP_K

    def _embed(self, texts: Iterable[str], started: Callable[[int], None] = lambda _: None) -> None:
        """Make sure the store has a vector for each text, embedding only those it has not.

        `started` is told how many those are, if any.
        """
        by_key = {self._key(text): text for text in texts}
        missing = self._vectors.missing(list(by_key))
        if missing:
            started(len(missing))
        for start in range(0, len(missing), _EMBEDDING_BATCH):
            keys = missing[start : start + _EMBEDDING_BATCH]
            vectors = self._embedder.embed([by_key[key] for key in keys])
            self._vectors.add(dict(zip(keys, vectors, strict=True)))

    def retrieve(self, claim: str, linked: tuple[str, ...]) -> tuple[Passage, ...]:
        return tuple(self._passage(claim, path) for path in linked)

    def _passage(self, claim: str, path: str) -> Passage:
        chunked = self._chunked[path]
        by_keyword = self._keywords.rank(claim, path, TOP_K) if self._is_long(path) else []
        if not by_keyword:
            return Passage(raw_source=path, text=self._texts[path], whole=True)
        # Claims are kept like chunks, so judging the same Claim again embeds nothing.
        self._embed([*chunked.chunks, claim])
        by_vector = self._vectors.rank(
            self._key(claim), [self._key(text) for text in chunked.chunks], TOP_K
        )
        # Fusion alone drops a first place when the searches agree on enough of the others.
        best = dict.fromkeys([by_keyword[0], by_vector[0], *_fuse([by_keyword, by_vector])])
        return Passage(raw_source=path, text=_assemble(chunked, list(best)[:TOP_K]), whole=False)
