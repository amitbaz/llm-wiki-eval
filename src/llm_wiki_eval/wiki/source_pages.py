"""Follows links from a page of the Wiki through a source page to its Raw Source (docs/adr/0012).

A source page is a page in the `sources` folder of the wiki folder whose text names exactly one Raw
Source by its path from the Wiki root, such as `raw/a.md`, maybe after other folders, as in
`benchmark/raw/a.md`. The name may be plain text, code, a link or frontmatter.
"""

import re
from dataclasses import dataclass
from pathlib import Path

from llm_wiki_eval.wiki.document import frontmatter_lines
from llm_wiki_eval.wiki.files import read_markdown
from llm_wiki_eval.wiki.links import (
    WIKILINK_RE,
    link_lines,
    markdown_file_of,
    path_links,
    without_code,
)

SOURCES_FOLDER = "sources"
"""The folder of the wiki folder that holds the source pages."""

_PATH_RE = re.compile(r"[^\s`'\"()<>\[\]{},;|*]+\.md(?![\w/-]|\.\w)")
_SOURCES_KEY_RE = re.compile(r"^sources\s*:\s*(.*?)\s*$")
_LIST_ITEM_RE = re.compile(r"^\s*-\s+(.*?)\s*$")


@dataclass(frozen=True)
class FollowedLink:
    """A link to a source page, or a source page's own name of its Raw Source."""

    target: str
    """As written."""
    line: int
    raw_source: Path


def _named_raw_sources(text: str, raw_sources: dict[str, Path]) -> list[FollowedLink]:
    """Each Raw Source the text names by its path from the Wiki root, at its first mention."""
    found: dict[Path, FollowedLink] = {}
    for number, line in enumerate(text.splitlines(), start=1):
        for token in _PATH_RE.findall(line):
            parts = token.split("/")
            for start in range(len(parts)):
                file = raw_sources.get("/".join(parts[start:]))
                if file is not None:
                    found.setdefault(file, FollowedLink(token, number, file))
                    break
    return list(found.values())


def _frontmatter_sources(text: str) -> list[tuple[int, str]]:
    """The items of a `sources:` key in frontmatter, with their lines, apart from wikilinks."""
    items: list[tuple[int, str]] = []
    in_list = False
    for number, line in frontmatter_lines(text):
        if in_list and (item := _LIST_ITEM_RE.match(line)):
            items.append((number, item[1]))
            continue
        in_list = False
        if key := _SOURCES_KEY_RE.match(line):
            value = key[1]
            if not value:
                in_list = True
            elif value.startswith("[") and value.endswith("]"):
                items.extend((number, item) for item in value[1:-1].split(","))
            else:
                items.append((number, value))
    names = [(number, item.strip().strip("\"'").strip()) for number, item in items]
    return [(number, name) for number, name in names if name and "[[" not in name]


class SourcePages:
    """The source pages of a Wiki, and the links from its pages to them."""

    def __init__(self, root: Path, wiki_dir: Path, pages: list[Path], raw_sources: dict[str, Path]):
        """`raw_sources` maps each Raw Source's path from the Wiki root to its file."""
        self._root = root.absolute()
        self._pages = [
            (page.resolve(), page.relative_to(wiki_dir).as_posix().lower()) for page in pages
        ]
        self._own: dict[Path, FollowedLink] = {}
        for page in pages:
            if page.relative_to(wiki_dir).parts[0] != SOURCES_FOLDER:
                continue
            named = _named_raw_sources(read_markdown(page), raw_sources)
            if len(named) == 1:
                self._own[page.resolve()] = named[0]

    def own_link(self, page: Path) -> FollowedLink | None:
        """The name of its Raw Source in a source page."""
        return self._own.get(page.resolve())

    def _by_name(self, name: str) -> FollowedLink | None:
        """The source page a wikilink names, when no other page has that name."""
        name = name.strip().lower()
        if not name.endswith(".md"):
            name += ".md"
        matches = [page for page, path in self._pages if path == name or path.endswith(f"/{name}")]
        return self._own.get(matches[0]) if len(matches) == 1 else None

    def _by_path(self, folder: Path, target: str) -> FollowedLink | None:
        path = markdown_file_of(target)
        if path is None:
            return None
        base = self._root if path.startswith("/") else folder
        return self._own.get((base / path.lstrip("/")).resolve())

    def links(self, page: Path, text: str) -> list[FollowedLink]:
        """The links from a page to source pages, each standing for the source page's Raw Source."""
        folder = page.absolute().parent
        in_frontmatter = {number for number, _ in frontmatter_lines(text)}
        found: list[FollowedLink] = []

        def follow(target: str, line: int, source_page: FollowedLink | None) -> None:
            if source_page is not None:
                found.append(FollowedLink(target, line, source_page.raw_source))

        for number, line in link_lines(text):
            prose = without_code(line)
            for target in path_links(prose, bare_angle_links=number not in in_frontmatter):
                follow(target, number, self._by_path(folder, target))
            for match in WIKILINK_RE.finditer(prose):
                follow(match[0], number, self._by_name(match[1]))
        for number, name in _frontmatter_sources(text):
            follow(name, number, self._by_name(name))
        return found
