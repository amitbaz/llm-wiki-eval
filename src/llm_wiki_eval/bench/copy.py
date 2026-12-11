"""Copies a Wiki, so that faults are never planted in the original."""

from collections.abc import Mapping
from pathlib import Path

from llm_wiki_eval.wiki import Layout


def copy_wiki(root: Path, layout: Layout, to: Path, changed: Mapping[str, str]) -> None:
    """Copies the Markdown files of the raw and wiki folders, all that is read of a Wiki.

    `changed` gives new text for some of them, by path from the Wiki root.
    """
    for folder in (layout.raw_dir, layout.wiki_dir):
        for path in sorted((root / folder).rglob("*.md")):
            if not path.is_file():
                continue
            copied = to / path.relative_to(root)
            copied.parent.mkdir(parents=True, exist_ok=True)
            new = changed.get(path.relative_to(root).as_posix())
            copied.write_bytes(path.read_bytes() if new is None else new.encode("utf-8"))
