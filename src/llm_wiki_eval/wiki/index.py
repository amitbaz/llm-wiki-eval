"""Reads the entries of a Wiki's index: the Articles it lists and, if recorded, their dates.

What counts as drift follows the index consistency rules of the karpathy-llm-wiki skill's lint
(Astro-Han/karpathy-llm-wiki, MIT, Copyright (c) 2026 Yuhan Lei). See docs/adr/0001.
"""

import os
import re
from dataclasses import dataclass
from pathlib import Path
from typing import NamedTuple

from llm_wiki_eval.wiki.document import frontmatter_lines
from llm_wiki_eval.wiki.files import NOT_ARTICLES, read_markdown
from llm_wiki_eval.wiki.links import (
    WIKILINK_RE,
    link_lines,
    markdown_file_of,
    path_links,
    without_code,
)

_DATE_RE = re.compile(r"\d{4}-\d{2}-\d{2}")
_SEPARATOR_CELL_RE = re.compile(r"^:?-+:?$")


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


class _Listing(NamedTuple):
    target: str
    article: str | None


class _ArticleFinder:
    def __init__(self, root: Path, wiki_dir: Path, articles: list[str]) -> None:
        self._root = root.absolute()
        self._wiki_dir = Path(os.path.normpath(self._root / wiki_dir))
        self._by_path = {Path(os.path.normpath(self._root / a)): a for a in articles}
        self._articles = articles

    def by_path(self, folder: Path, target: str) -> _Listing | None:
        """None if the link is not to a Markdown file in the wiki folder."""
        path = markdown_file_of(target)
        if path is None:
            return None
        base = self._root if path.startswith("/") else folder
        candidate = Path(os.path.normpath(base / path.lstrip("/")))
        if not candidate.is_relative_to(self._wiki_dir):
            return None
        if candidate.relative_to(self._wiki_dir).as_posix() in NOT_ARTICLES:
            return None
        article = self._by_path.get(candidate)
        if article is None and candidate.exists():
            resolved = candidate.resolve()
            article = next((a for p, a in self._by_path.items() if p.resolve() == resolved), None)
        return _Listing(target, article)

    def by_name(self, wikilink: str, name: str) -> _Listing | None:
        """None if no Article has the name: an unwritten Article is not drift."""
        name = name.strip().lower()
        if not name.endswith(".md"):
            name += ".md"
        for article in self._articles:
            lowered = article.lower()
            if lowered.endswith(f"/{name}") or lowered == name:
                return _Listing(wikilink, article)
        return None


def load_index(root: Path, wiki_dir: Path, articles: list[str]) -> Index | None:
    """The index, if the Wiki has one; `articles` are the Article paths from the Wiki root."""
    path = root / wiki_dir / "index.md"
    if not path.is_file():
        return None
    finder = _ArticleFinder(root, wiki_dir, articles)
    entries: list[IndexEntry] = []
    updated_column: int | None = None
    text = read_markdown(path)
    in_frontmatter = {number for number, _ in frontmatter_lines(text)}
    for number, line in link_lines(text):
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
        targets = path_links(prose, bare_angle_links=number not in in_frontmatter)
        found = [finder.by_path(path.absolute().parent, target) for target in targets]
        found += [finder.by_name(match[0], match[1]) for match in WIKILINK_RE.finditer(prose)]
        entries.extend(
            IndexEntry(target=listing.target, line=number, article=listing.article, updated=updated)
            for listing in found
            if listing is not None
        )
    return Index(path=path.relative_to(root).as_posix(), entries=tuple(entries))
