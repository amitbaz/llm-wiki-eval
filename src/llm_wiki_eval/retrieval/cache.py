"""Where caches live, and how they are removed. Never inside a Wiki."""

import os
import shutil
import sqlite3
from collections.abc import Generator
from contextlib import closing, contextmanager
from pathlib import Path

from platformdirs import user_cache_path

CACHE_DIR_VARIABLE = "LLM_WIKI_EVAL_CACHE_DIR"
_TAG = "CACHEDIR.TAG"
_TAG_TEXT = (
    "Signature: 8a477f597d28d172789f06886806bc55\n"
    "# This file is a cache directory tag created by llm-wiki-eval.\n"
    "# For information about cache directory tags, see https://bford.info/cachedir/\n"
)
_OWNER_LINE = "created by llm-wiki-eval"
_RETRIEVAL = "retrieval"
_CHECKPOINTS = "checkpoints"
_MODELS = "models"
_BUSY_SECONDS = 60
"""How long to wait while another thread or run writes to the same file."""


class NotACacheError(Exception):
    """The directory was not made by llm-wiki-eval, so nothing in it is removed."""


def default_cache_dir() -> Path:
    """The environment variable's directory if set, else the platform's user cache directory."""
    if override := os.environ.get(CACHE_DIR_VARIABLE):
        return Path(override).expanduser()
    return user_cache_path("llm-wiki-eval", appauthor=False)


def prepare_index(cache_dir: Path, name: str) -> Path:
    """The file for a retrieval index, its folder created and tagged as a cache if new."""
    return _prepare(cache_dir, _RETRIEVAL) / f"{name}.sqlite3"


@contextmanager
def connect(database: Path) -> Generator[sqlite3.Connection]:
    """A connection of its own, for one thread, whose changes are saved if nothing is raised."""
    with closing(sqlite3.connect(database, timeout=_BUSY_SECONDS)) as connection, connection:
        yield connection


def prepare_models(cache_dir: Path) -> Path:
    """The folder for downloaded models, created and tagged as a cache if new."""
    return _prepare(cache_dir, _MODELS)


def checkpoint_file(cache_dir: Path, run: str) -> Path:
    """Where the checkpoints of a run are kept. Creates nothing."""
    return cache_dir / _CHECKPOINTS / f"{run}.sqlite3"


def prepare_checkpoints(cache_dir: Path, run: str) -> Path:
    """The run's checkpoint file, its folder created and tagged as a cache if new."""
    _prepare(cache_dir, _CHECKPOINTS)
    return checkpoint_file(cache_dir, run)


def discard_checkpoints(cache_dir: Path, run: str) -> None:
    """Remove the run's checkpoint file and what SQLite keeps beside it."""
    path = checkpoint_file(cache_dir, run)
    for suffix in ("", "-wal", "-shm"):
        path.with_name(path.name + suffix).unlink(missing_ok=True)


def _prepare(cache_dir: Path, name: str) -> Path:
    folder = cache_dir / name
    folder.mkdir(parents=True, exist_ok=True)
    tag = cache_dir / _TAG
    if not tag.exists():
        tag.write_text(_TAG_TEXT, encoding="utf-8")
    return folder


def _is_ours(cache_dir: Path) -> bool:
    tag = cache_dir / _TAG
    return tag.is_file() and _OWNER_LINE in tag.read_text(encoding="utf-8", errors="replace")


def clear_cache(cache_dir: Path) -> bool:
    """Remove the files llm-wiki-eval put in the cache directory, and nothing else.

    The folder of downloaded models goes as a whole: the download library names the files in it.
    False when there was no cache. Raises NotACacheError for a directory without our tag.
    """
    if not cache_dir.exists():
        return False
    if not _is_ours(cache_dir):
        raise NotACacheError(
            f"{cache_dir} has no llm-wiki-eval {_TAG}, so it is not treated as a cache; "
            "nothing was removed"
        )
    folders = [cache_dir / _RETRIEVAL, cache_dir / _CHECKPOINTS]
    for folder in folders:
        if folder.is_dir() and not folder.is_symlink():
            for path in folder.iterdir():
                if path.is_file() and not path.is_symlink() and ".sqlite3" in path.name:
                    path.unlink()
            if not any(folder.iterdir()):
                folder.rmdir()
    models = cache_dir / _MODELS
    if models.is_dir() and not models.is_symlink():
        shutil.rmtree(models)
    if not any(folder.exists() for folder in (*folders, models)):
        (cache_dir / _TAG).unlink()
    if not any(cache_dir.iterdir()):
        cache_dir.rmdir()
    return True
