"""Reads the entries of a Wiki's index: the Articles it lists and, if recorded, their dates."""

import os
import re
from dataclasses import dataclass
from pathlib import Path

from llm_wiki_eval.wiki.document import prose_lines
from llm_wiki_eval.wiki.links import WIKILINK_RE, markdown_file_of, path_links, without_code

_DATE_RE = re.compile(r"\d{4}-\d{2}-\d{2}")
_SEPARATOR_CELL_RE = re.compile(r"^:?-+:?$")
_SKIP_FILES = {"index.md", "log.md"}


@dataclass(frozen=True)
class IndexEntry:
    target: str
    """As written in the index."""
    line: int
    article: str | None
    """The Article listed, relative to the Wiki root, or None if no Article file is there."""
    updated: str | None
    """The date in the row's `Updated` column, when the index has one."""


@dataclass(frozen=True)
class Index:
    path: str
    """Relative to the Wiki root."""
    entries: tuple[IndexEntry, ...]


def _cells(line: str) -> list[str] | None:
    stripped = line.strip()
    if not stripped.startswith("|"):
        return None
    return [cell.strip() for cell in stripped.strip("|").split("|")]


class _ArticleFinder:
    def __init__(self, root: Path, wiki_dir: Path, articles: list[str]) -> None:
        self._root = root.absolute()
        self._wiki_dir = Path(os.path.normpath(self._root / wiki_dir))
        self._by_path = {Path(os.path.normpath(self._root / a)): a for a in articles}
        self._articles = articles

    def by_path(self, folder: Path, target: str) -> IndexEntry | None:
        """None if the link is not to a page in the wiki folder."""
        path = markdown_file_of(target)
        if path is None:
            return None
        base = self._root if path.startswith("/") else folder
        candidate = Path(os.path.normpath(base / path.lstrip("/")))
        if not candidate.is_relative_to(self._wiki_dir):
            return None
        if candidate.relative_to(self._wiki_dir).as_posix() in _SKIP_FILES:
            return None
        article = self._by_path.get(candidate)
        if article is None and candidate.exists():
            resolved = candidate.resolve()
            article = next((a for p, a in self._by_path.items() if p.resolve() == resolved), None)
        return IndexEntry(target=target, line=0, article=article, updated=None)

    def by_name(self, wikilink: str, name: str) -> IndexEntry | None:
        """None if no Article has the name: a wikilink to a page not yet written is not drift."""
        name = name.strip().lower()
        if not name.endswith(".md"):
            name += ".md"
        for article in self._articles:
            lowered = article.lower()
            if lowered.endswith(f"/{name}") or lowered == name:
                return IndexEntry(target=wikilink, line=0, article=article, updated=None)
        return None


def load_index(root: Path, wiki_dir: Path, articles: list[str]) -> Index | None:
    """The index, if the Wiki has one; `articles` are the Article paths from the Wiki root."""
    path = root / wiki_dir / "index.md"
    if not path.is_file():
        return None
    finder = _ArticleFinder(root, wiki_dir, articles)
    entries: list[IndexEntry] = []
    updated_column: int | None = None
    for number, line in prose_lines(path.read_text("utf-8", errors="replace")):
        cells = _cells(line)
        if cells is None:
            updated_column = None
        elif any(cell.lower() == "updated" for cell in cells):
            updated_column = [cell.lower() for cell in cells].index("updated")
            continue
        elif all(_SEPARATOR_CELL_RE.match(cell) for cell in cells if cell):
            continue
        updated = None
        if cells is not None and updated_column is not None and updated_column < len(cells):
            date = _DATE_RE.search(cells[updated_column])
            updated = date[0] if date else None
        prose = without_code(line)
        found = [finder.by_path(path.absolute().parent, target) for target in path_links(prose)]
        found += [finder.by_name(match[0], match[1]) for match in WIKILINK_RE.finditer(prose)]
        entries.extend(
            IndexEntry(target=entry.target, line=number, article=entry.article, updated=updated)
            for entry in found
            if entry is not None
        )
    return Index(path=path.relative_to(root).as_posix(), entries=tuple(entries))
