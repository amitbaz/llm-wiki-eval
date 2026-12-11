"""Builds small hand-made fixture Wikis on disk."""

import hashlib
from collections.abc import Callable
from pathlib import Path

import pytest

MakeWiki = Callable[[dict[str, str]], Path]

RAW = """# Widgets

> Source: https://example.com/widgets
> Collected: 2026-01-02
> Published: 2026-01-01

Widgets are blue.
"""


@pytest.fixture
def make_wiki(tmp_path: Path) -> MakeWiki:
    def build(files: dict[str, str]) -> Path:
        root = tmp_path / "my-wiki"
        (root / "wiki").mkdir(parents=True)
        for name, content in files.items():
            path = root / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(content, encoding="utf-8")
        return root

    return build


def tree_hash(root: Path) -> str:
    """Changes when any file or folder under root is added, removed or edited."""
    digest = hashlib.sha256()
    for path in sorted(root.rglob("*")):
        digest.update(path.relative_to(root).as_posix().encode() + b"\0")
        if path.is_file():
            digest.update(path.read_bytes() + b"\0")
    return digest.hexdigest()


@pytest.fixture(autouse=True)
def cache_dir(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """Keeps every test's cache out of the real user cache directory."""
    path = tmp_path / "cache"
    monkeypatch.setenv("LLM_WIKI_EVAL_CACHE_DIR", str(path))
    return path
