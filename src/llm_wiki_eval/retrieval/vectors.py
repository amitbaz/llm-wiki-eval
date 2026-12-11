"""Keeps embeddings, and ranks them by similarity."""

import json
import sqlite3
from collections.abc import Generator, Mapping, Sequence
from contextlib import closing, contextmanager
from pathlib import Path
from typing import Protocol

import numpy as np

_SCHEMA = "CREATE TABLE IF NOT EXISTS embeddings (key TEXT PRIMARY KEY, vector BLOB NOT NULL)"
_DTYPE = np.dtype("<f4")


class VectorStore(Protocol):
    """Vectors by key. Vectors that are compared with each other must be of the same model."""

    def missing(self, keys: Sequence[str]) -> list[str]:
        """The keys with no vector yet, in order."""
        ...

    def add(self, vectors: Mapping[str, Sequence[float]]) -> None: ...

    def rank(self, query: str, keys: Sequence[str], limit: int) -> list[int]:
        """Positions in `keys` of the vectors most similar to that of the key `query`, best first.

        Every key must have a vector.
        """
        ...


class SqliteVectorStore:
    """One SQLite file, searched by exact brute-force cosine (docs/adr/0003)."""

    def __init__(self, database: Path) -> None:
        self._database = database
        with self._connect() as db:
            db.execute(_SCHEMA)

    @contextmanager
    def _connect(self) -> Generator[sqlite3.Connection]:
        with closing(sqlite3.connect(self._database)) as connection, connection:
            yield connection

    def missing(self, keys: Sequence[str]) -> list[str]:
        with self._connect() as db:
            rows = db.execute(
                "SELECT key FROM embeddings WHERE key IN (SELECT value FROM json_each(?))",
                (json.dumps(keys),),
            ).fetchall()
        stored = {key for (key,) in rows}
        return [key for key in keys if key not in stored]

    def add(self, vectors: Mapping[str, Sequence[float]]) -> None:
        """Vectors are stored with length 1, so their dot product is their cosine."""
        rows: list[tuple[str, bytes]] = []
        for key, values in vectors.items():
            vector = np.asarray(values, dtype=_DTYPE)
            length = float(np.linalg.norm(vector))
            rows.append((key, (vector / length if length else vector).astype(_DTYPE).tobytes()))
        with self._connect() as db:
            # Another run may have stored the same text in the meantime.
            db.executemany("INSERT OR IGNORE INTO embeddings (key, vector) VALUES (?, ?)", rows)

    def rank(self, query: str, keys: Sequence[str], limit: int) -> list[int]:
        with self._connect() as db:
            stored: dict[str, bytes] = dict(
                db.execute(
                    "SELECT key, vector FROM embeddings "
                    "WHERE key IN (SELECT value FROM json_each(?))",
                    (json.dumps([query, *keys]),),
                ).fetchall()
            )
        matrix = np.stack([np.frombuffer(stored[key], dtype=_DTYPE) for key in keys])
        similarity = matrix @ np.frombuffer(stored[query], dtype=_DTYPE)
        return [int(position) for position in np.argsort(-similarity, kind="stable")[:limit]]
