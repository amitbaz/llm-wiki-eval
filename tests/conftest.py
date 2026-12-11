"""Builds small hand-made fixture Wikis on disk."""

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
