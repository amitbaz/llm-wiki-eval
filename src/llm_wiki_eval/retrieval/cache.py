"""Where caches live, and how they are removed. Never inside a Wiki."""

import os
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


class NotACacheError(Exception):
    """The directory was not made by llm-wiki-eval, so nothing in it is removed."""


def default_cache_dir() -> Path:
    """The environment variable's directory if set, else the platform's user cache directory."""
    if override := os.environ.get(CACHE_DIR_VARIABLE):
        return Path(override).expanduser()
    return user_cache_path("llm-wiki-eval", appauthor=False)


def prepare_cache(cache_dir: Path) -> Path:
    """The folder for retrieval indexes, created and tagged as a cache if new."""
    folder = cache_dir / _RETRIEVAL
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

    False when there was no cache. Raises NotACacheError for a directory without our tag.
    """
    if not cache_dir.exists():
        return False
    if not _is_ours(cache_dir):
        raise NotACacheError(
            f"{cache_dir} has no llm-wiki-eval {_TAG}, so it is not treated as a cache; "
            "nothing was removed"
        )
    folder = cache_dir / _RETRIEVAL
    if folder.is_dir() and not folder.is_symlink():
        for path in folder.iterdir():
            if path.is_file() and not path.is_symlink() and ".sqlite3" in path.name:
                path.unlink()
        if not any(folder.iterdir()):
            folder.rmdir()
    if not folder.exists():
        (cache_dir / _TAG).unlink()
    if not any(cache_dir.iterdir()):
        cache_dir.rmdir()
    return True
