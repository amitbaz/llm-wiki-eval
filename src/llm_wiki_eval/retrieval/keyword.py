"""BM25 keyword search over Raw Source chunks, in a SQLite FTS5 index kept in the cache."""

import hashlib
import re
import sqlite3
from collections.abc import Generator, Iterable
from contextlib import closing, contextmanager
from pathlib import Path

from llm_wiki_eval.retrieval.base import Passage
from llm_wiki_eval.retrieval.cache import prepare_cache
from llm_wiki_eval.retrieval.chunks import CHUNKER_VERSION, Chunked, chunk
from llm_wiki_eval.wiki import RawSource

TOP_K = 3
"""Chunks of each linked Raw Source a Claim is judged against, best first."""
_GAP = "\n\n[…]\n\n"
"""Marks text of the Raw Source left out between two parts of a passage."""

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


def _query(claim: str) -> str:
    """Any word of the Claim, each quoted so FTS5 reads none of them as an operator."""
    words = dict.fromkeys(word.lower() for word in re.findall(r"\w+", claim))
    return " OR ".join(f'"{word}"' for word in words)


class KeywordRetriever:
    """Judges a Claim against the lead and best BM25 chunks of each linked Raw Source.

    One index per Wiki, so ranking depends only on that Wiki's Raw Sources. A Raw Source is
    re-chunked only when its text or the chunker changes.
    """

    def __init__(
        self, raw_sources: Iterable[RawSource], wiki_root: Path, cache_dir: Path, top_k: int = TOP_K
    ) -> None:
        self._texts = {raw.path: raw.text for raw in raw_sources}
        self._top_k = top_k
        self._chunked: dict[str, Chunked] = {}
        key = hashlib.sha256(str(wiki_root.resolve()).encode()).hexdigest()[:16]
        self._database = prepare_cache(cache_dir) / f"{key}.sqlite3"
        self._sync()

    @contextmanager
    def _connect(self) -> Generator[sqlite3.Connection]:
        with closing(sqlite3.connect(self._database)) as connection, connection:
            yield connection

    def _sync(self) -> None:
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
                chunks = self._chunks(path).chunks
                db.execute("DELETE FROM chunks WHERE path = ?", (path,))
                db.executemany(
                    "INSERT INTO chunks (text, path, ordinal) VALUES (?, ?, ?)",
                    [(text, path, ordinal) for ordinal, text in enumerate(chunks)],
                )
                db.execute(
                    "INSERT OR REPLACE INTO sources (path, digest, chunks) VALUES (?, ?, ?)",
                    (path, digest, len(chunks)),
                )

    def _chunks(self, path: str) -> Chunked:
        if path not in self._chunked:
            self._chunked[path] = chunk(self._texts[path])
        return self._chunked[path]

    def retrieve(self, claim: str, linked: tuple[str, ...]) -> tuple[Passage, ...]:
        return tuple(self._passage(claim, path) for path in linked)

    def _passage(self, claim: str, path: str) -> Passage:
        chunked = self._chunks(path)
        query = _query(claim)
        best: list[tuple[int, str]] = []
        if query:
            with self._connect() as db:
                best = db.execute(
                    "SELECT ordinal, text FROM chunks WHERE chunks MATCH ? AND path = ? "
                    "ORDER BY bm25(chunks) LIMIT ?",
                    (query, path, self._top_k),
                ).fetchall()
        if len(best) == len(chunked.chunks):
            return Passage(raw_source=path, text=self._texts[path], whole=True)
        if not best:
            return Passage(raw_source=path, text="", whole=False)
        text = chunked.lead
        previous = -1
        for ordinal, chunk_text in sorted(best):
            separator = "\n\n" if ordinal == previous + 1 else _GAP
            text = f"{text}{separator}{chunk_text}" if text else chunk_text
            previous = ordinal
        if previous != len(chunked.chunks) - 1:
            text += _GAP.rstrip()
        return Passage(raw_source=path, text=text, whole=False)
