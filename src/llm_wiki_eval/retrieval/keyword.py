"""BM25 keyword search over Raw Source chunks, in a SQLite FTS5 index kept in the cache."""

import hashlib
import re
import sqlite3
from collections.abc import Generator, Iterable
from contextlib import closing, contextmanager
from pathlib import Path

from llm_wiki_eval.retrieval.base import IndexProgress, Passage
from llm_wiki_eval.retrieval.cache import prepare_index
from llm_wiki_eval.retrieval.chunks import CHUNKER_VERSION, Chunked, chunk
from llm_wiki_eval.wiki import RawSource

TOP_K = 3
"""Chunks of each linked Raw Source a Claim is judged against, best first."""
TOP_SOURCES = 3
"""Raw Sources given by a search of all of them, best first; each costs one LLM call to judge."""
_LEAD = -1
"""The ordinal a lead is indexed under, so a search finds a Raw Source by its title too."""
_GAP = "[…]"
"""Marks text of the Raw Source left out of a passage."""
_STOPWORDS = frozenset(
    [
        "a",
        "an",
        "and",
        "are",
        "as",
        "at",
        "be",
        "been",
        "but",
        "by",
        "can",
        "do",
        "does",
        "for",
        "from",
        "has",
        "have",
        "if",
        "in",
        "into",
        "is",
        "it",
        "its",
        "not",
        "of",
        "on",
        "or",
        "so",
        "than",
        "that",
        "the",
        "their",
        "then",
        "there",
        "these",
        "they",
        "this",
        "to",
        "was",
        "were",
        "when",
        "which",
        "while",
        "who",
        "will",
        "with",
    ]
)
"""Words so common that matching them says nothing about relevance."""

_SCHEMA = """
CREATE TABLE IF NOT EXISTS sources (
    path TEXT PRIMARY KEY,
    digest TEXT NOT NULL,
    chunks INTEGER NOT NULL
);
CREATE VIRTUAL TABLE IF NOT EXISTS chunks
    USING fts5(text, path UNINDEXED, ordinal UNINDEXED, tokenize = 'porter unicode61');
"""


def _digest(text: str) -> str:
    return hashlib.sha256(f"{CHUNKER_VERSION}\0{text}".encode()).hexdigest()


def _match(query: str) -> str:
    """Any word of the query but stopwords, each quoted so FTS5 reads none as an operator."""
    words = dict.fromkeys(
        word for word in re.findall(r"\w+", query.lower()) if word not in _STOPWORDS
    )
    return " OR ".join(f'"{word}"' for word in words)


def _assemble(chunked: Chunked, best: list[tuple[int, str]]) -> str:
    """The lead, then the chosen chunks in document order, marking where text is left out."""
    parts = [chunked.lead] if chunked.lead else []
    previous = -1
    for ordinal, text in sorted(best):
        if ordinal != previous + 1:
            parts.append(_GAP)
        parts.append(text)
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
    by_size = sorted(enumerate(chunked.chunks), key=lambda item: len(item[1]), reverse=True)
    return len(_assemble(chunked, by_size[:TOP_K]))


class KeywordRetriever:
    """Finds the lead and best BM25 chunks of Raw Sources for a query.

    A linked Raw Source of at most `TOP_K` chunks, or with no chunk sharing a word with the query,
    is given whole: a retrieval miss must not pass for an Unsupported Claim. One index per Wiki, so
    ranking depends only on that Wiki's Raw Sources. A Raw Source is re-chunked only when its
    text or the chunker changes.
    """

    def __init__(
        self,
        raw_sources: Iterable[RawSource],
        wiki_root: Path,
        cache_dir: Path,
        progress: IndexProgress,
    ) -> None:
        self._texts = {raw.path: raw.text for raw in raw_sources}
        self._chunked: dict[str, Chunked] = {}
        key = hashlib.sha256(str(wiki_root.resolve()).encode()).hexdigest()[:16]
        self._database = prepare_index(cache_dir, key)
        progress.indexing_started(len(self._texts), cache_dir)
        progress.indexing_done(len(self._texts), self._sync())

    @contextmanager
    def _connect(self) -> Generator[sqlite3.Connection]:
        with closing(sqlite3.connect(self._database)) as connection, connection:
            yield connection

    def _sync(self) -> int:
        """Bring the index in line with the Raw Sources; the number new or changed."""
        indexed = 0
        with self._connect() as db:
            db.executescript(_SCHEMA)
            stored = dict(db.execute("SELECT path, digest FROM sources").fetchall())
            for path in stored.keys() - self._texts.keys():
                db.execute("DELETE FROM chunks WHERE path = ?", (path,))
                db.execute("DELETE FROM sources WHERE path = ?", (path,))
            for path, text in self._texts.items():
                digest = _digest(text)
                if stored.get(path) == digest:
                    continue
                indexed += 1
                chunked = self._chunks(path)
                chunks = chunked.chunks
                if path in stored:
                    # Scans the whole index, so only for a Raw Source that changed.
                    db.execute("DELETE FROM chunks WHERE path = ?", (path,))
                db.executemany(
                    "INSERT INTO chunks (text, path, ordinal) VALUES (?, ?, ?)",
                    [(text, path, ordinal) for ordinal, text in enumerate(chunks)]
                    + ([(chunked.lead, path, _LEAD)] if chunked.lead else []),
                )
                db.execute(
                    "INSERT OR REPLACE INTO sources (path, digest, chunks) VALUES (?, ?, ?)",
                    (path, digest, len(chunks)),
                )
        return indexed

    def _chunks(self, path: str) -> Chunked:
        if path not in self._chunked:
            self._chunked[path] = chunk(self._texts[path])
        return self._chunked[path]

    def retrieve(self, query: str, linked: tuple[str, ...]) -> tuple[Passage, ...]:
        return tuple(self._passage(query, path) for path in linked)

    def search(self, query: str, excluded: tuple[str, ...]) -> tuple[Passage, ...]:
        """Raw Sources are ranked by their best chunk, or their lead when that matches better."""
        match = _match(query)
        if not match:
            return ()
        best: list[str] = []
        with self._connect() as db:
            ranked = db.execute(
                "SELECT path FROM chunks WHERE chunks MATCH ? ORDER BY bm25(chunks), path",
                (match,),
            )
            for (path,) in ranked:
                if path not in excluded and path not in best:
                    best.append(path)
                if len(best) == TOP_SOURCES:
                    break
        return tuple(self._passage(query, path) for path in best)

    def _passage(self, query: str, path: str) -> Passage:
        chunked = self._chunks(path)
        match = _match(query)
        best: list[tuple[int, str]] = []
        if match and len(chunked.chunks) > TOP_K:
            with self._connect() as db:
                best = db.execute(
                    "SELECT ordinal, text FROM chunks WHERE chunks MATCH ? AND path = ? "
                    "AND ordinal != ? ORDER BY bm25(chunks) LIMIT ?",
                    (match, path, _LEAD, TOP_K),
                ).fetchall()
        if not best:
            return Passage(raw_source=path, text=self._texts[path], whole=True)
        return Passage(raw_source=path, text=_assemble(chunked, best), whole=False)
