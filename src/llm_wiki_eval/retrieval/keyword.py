"""BM25 keyword search over Raw Source chunks, in a SQLite FTS5 index kept in the cache."""

import hashlib
import re
from collections.abc import Mapping
from pathlib import Path

from llm_wiki_eval.retrieval.cache import connect, prepare_index
from llm_wiki_eval.retrieval.chunks import CHUNKER_VERSION, Chunked

TOP_SOURCES = 3
"""Raw Sources given by a search of all of them, best first; each costs one LLM call to judge."""
_INDEX_VERSION = "2"
"""Bump when what is indexed changes, so the index is rebuilt without embedding chunks again."""
_LEAD = -1
"""The ordinal a lead is indexed under, so a search finds a Raw Source by its title too."""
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
    return hashlib.sha256(f"{CHUNKER_VERSION}\0{_INDEX_VERSION}\0{text}".encode()).hexdigest()


def _match(query: str) -> str:
    """Any word of the query but stopwords, each quoted so FTS5 reads none as an operator."""
    words = dict.fromkeys(
        word for word in re.findall(r"\w+", query.lower()) if word not in _STOPWORDS
    )
    return " OR ".join(f'"{word}"' for word in words)


def index_file(cache_dir: Path, wiki_root: Path) -> Path:
    """The file for a Wiki's index, its folder created if new."""
    key = hashlib.sha256(str(wiki_root.resolve()).encode()).hexdigest()[:16]
    return prepare_index(cache_dir, key)


class KeywordIndex:
    """Ranks Raw Sources, and the chunks of one, by the words they share with a query.

    One index per Wiki, so ranking depends only on that Wiki's Raw Sources. A Raw Source is
    indexed again only when its text or the chunker changes.
    """

    def __init__(
        self, texts: Mapping[str, str], chunked: Mapping[str, Chunked], database: Path
    ) -> None:
        """The text and chunks of each Raw Source, by path."""
        self._texts = texts
        self._chunked = chunked
        self._database = database

    def sync(self) -> int:
        """Bring the index in line with the Raw Sources; the number new or changed."""
        indexed = 0
        with connect(self._database) as db:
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
                chunked = self._chunked[path]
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

    def rank(self, query: str, path: str, limit: int) -> list[int]:
        """The ordinals of the Raw Source's best BM25 chunks, best first. Only those sharing a word
        with the query."""
        match = _match(query)
        if not match:
            return []
        with connect(self._database) as db:
            rows = db.execute(
                "SELECT ordinal FROM chunks WHERE chunks MATCH ? AND path = ? AND ordinal != ? "
                "ORDER BY bm25(chunks) LIMIT ?",
                (match, path, _LEAD, limit),
            ).fetchall()
        return [ordinal for (ordinal,) in rows]

    def best_sources(self, query: str, excluded: tuple[str, ...]) -> list[str]:
        """The `TOP_SOURCES` best Raw Sources but those `excluded`, each ranked by its best chunk,
        or its lead when that matches better. Only those sharing a word with the query."""
        match = _match(query)
        best: list[str] = []
        if not match:
            return best
        with connect(self._database) as db:
            ranked = db.execute(
                "SELECT path FROM chunks WHERE chunks MATCH ? ORDER BY bm25(chunks), path",
                (match,),
            )
            for (path,) in ranked:
                if path not in excluded and path not in best:
                    best.append(path)
                if len(best) == TOP_SOURCES:
                    break
        return best
