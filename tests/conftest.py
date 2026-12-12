"""Builds small hand-made fixture Wikis on disk."""

import hashlib
from collections.abc import Callable, Generator
from contextlib import contextmanager
from datetime import UTC, datetime, timedelta
from importlib.metadata import version
from pathlib import Path
from typing import Any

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


class RunRecord:
    """Checks what outputs say of the run that wrote them, which is the one in the `with` block."""

    def __init__(self) -> None:
        # Outputs give the time in whole seconds.
        self.earliest = datetime.now(UTC).replace(microsecond=0)
        self.latest = self.earliest

    def is_in(self, document: dict[str, Any], *reports: str) -> None:
        """The JSON document and the Markdown reports name the version and time of this run."""
        produced_by = document["produced_by"]
        assert produced_by["version"] == version("llm-wiki-eval")
        started = datetime.fromisoformat(produced_by["started_at"])
        assert started.utcoffset() == timedelta(0)
        assert self.earliest <= started <= self.latest
        for report in reports:
            assert f"Evaluator: llm-wiki-eval {version('llm-wiki-eval')}\n" in report
            assert f"Run started: {started:%Y-%m-%d %H:%M:%S} UTC\n" in report


@contextmanager
def recorded_run() -> Generator[RunRecord]:
    record = RunRecord()
    yield record
    record.latest = datetime.now(UTC)
