"""Finds the Raw Links of each Article, following docs/adr/0004.

Article listing and `Raw:` field parsing are ported from `scripts/check_evidence.py` in
Astro-Han/karpathy-llm-wiki (MIT, Copyright (c) 2026 Yuhan Lei). See docs/adr/0001.
"""

import os
import re
from dataclasses import dataclass
from pathlib import Path

from llm_wiki_eval.wiki.document import (
    frontmatter_lines,
    header_lines,
    parse_document,
    prose_lines,
)
from llm_wiki_eval.wiki.index import Index, load_index
from llm_wiki_eval.wiki.links import WIKILINK_RE, markdown_file_of, path_links, without_code

_SKIP_FILES = {"index.md", "log.md"}
_RAW_FIELD_RE = re.compile(r"^>\s*Raw:")
_RAW_FIELD_LINK_RE = re.compile(r"\(([^)]+\.md)[^)]*\)")
_ARCHIVED_RE = re.compile(r"^>\s*Archived:")
_DATE_FIELD_RE = re.compile(r"^>\s*(Updated|Archived):\s*(\d{4}-\d{2}-\d{2})")
_FRONTMATTER_PATH_RE = re.compile(r"""(?:^|[\s"',\[])([^\s"',\[\]()<>]+\.md)(?=$|[\s"',\]])""")
_NO_MATERIAL_RE = re.compile(r"^## \[[^\]]*\]\s*ingest\s*\|\s*no material:\s*(\S+)", re.IGNORECASE)


@dataclass(frozen=True)
class Layout:
    """Where a Wiki keeps its Articles and Raw Sources, relative to its root."""

    wiki_dir: Path = Path("wiki")
    raw_dir: Path = Path("raw")


DEFAULT_LAYOUT = Layout()


@dataclass(frozen=True)
class RawLink:
    target: str
    """As written in the Article."""
    resolved: Path
    """The file `target` points to, which may not exist."""
    line: int
    in_raw: bool = True
    """False only for a `Raw:` field link that points outside the raw folder."""


@dataclass(frozen=True)
class Article:
    path: str
    """Relative to the Wiki root."""
    text: str
    raw_links: tuple[RawLink, ...]
    archived: bool
    updated: str | None
    """The date in the `Updated:` field, or `Archived:` for an archived Article."""


@dataclass(frozen=True)
class RawSource:
    path: str
    """Relative to the Wiki root."""
    resolved: Path
    body: str
    """The text without its title and metadata header, which are bookkeeping, not evidence."""
    logged_no_material: bool
    """The log records that its ingest added no material, so no Article needs to link to it."""


@dataclass(frozen=True)
class Wiki:
    root: Path
    articles: tuple[Article, ...]
    raw_sources: tuple[RawSource, ...]
    index: Index | None


class UnreadableWikiFileError(Exception):
    pass


class _RawLinkFinder:
    """Finds the links from one Article's text into the raw folder (docs/adr/0004)."""

    def __init__(self, root: Path, raw_dir: Path) -> None:
        self._root = root.absolute()
        self._raw_dir = self._root / raw_dir
        self._resolved_raw_dir = self._raw_dir.resolve()
        files = sorted(self._raw_dir.rglob("*.md")) if self._raw_dir.is_dir() else []
        self._raw_sources = [
            (file, f"{raw_dir.as_posix()}/{file.relative_to(self._raw_dir).as_posix()}".lower())
            for file in files
            if file.is_file()
        ]
        """Each Raw Source with its path from the Wiki root, lowercased for wikilinks."""

    @property
    def raw_source_files(self) -> list[Path]:
        return [file for file, _ in self._raw_sources]

    def is_in_raw(self, path: Path) -> bool:
        lexical = Path(os.path.normpath(path))
        return lexical.is_relative_to(self._raw_dir) or path.resolve().is_relative_to(
            self._resolved_raw_dir
        )

    def _path_link(self, bases: list[Path], target: str, line: int) -> RawLink | None:
        """A path link counts when it points to a `.md` file in the raw folder.

        `/` starts a path from the Wiki root; otherwise each base folder is tried in turn.
        """
        path = markdown_file_of(target)
        if path is None:
            return None
        if path.startswith("/"):
            bases, path = [self._root], path.lstrip("/")
        for base in bases:
            candidate = base / path
            if self.is_in_raw(candidate):
                return RawLink(target=target, resolved=candidate.resolve(), line=line)
        return None

    def _wikilinked(self, wikilink: str, name: str, line: int) -> list[RawLink]:
        """A wikilink names Raw Sources by file name, or by the end of their path, in any case."""
        name = name.strip().lower()
        if not name.endswith(".md"):
            name += ".md"
        return [
            RawLink(target=wikilink, resolved=file.resolve(), line=line)
            for file, path in self._raw_sources
            if path == name or path.endswith(f"/{name}")
        ]

    def raw_links(self, article: Path, text: str, *, skip_path_links_on: set[int]) -> list[RawLink]:
        folder = article.absolute().parent
        links: list[RawLink] = []
        for number, line in prose_lines(text):
            prose = without_code(line)
            if number not in skip_path_links_on:
                for target in path_links(prose):
                    link = self._path_link([folder], target, number)
                    if link:
                        links.append(link)
            for match in WIKILINK_RE.finditer(prose):
                links.extend(self._wikilinked(match[0], match[1], number))
        # Frontmatter often holds bare paths, written from the Article or from the Wiki root.
        for number, line in frontmatter_lines(text):
            for target in _FRONTMATTER_PATH_RE.findall(WIKILINK_RE.sub("", line)):
                link = self._path_link([folder, self._root], target, number)
                if link:
                    links.append(link)
        return links


def _raw_field_links(
    article: Path, header: list[tuple[int, str]], finder: _RawLinkFinder
) -> list[RawLink]:
    """Links in a `Raw:` field declare a source, so they count wherever they point."""
    links: list[RawLink] = []
    for number, line in header:
        if not _RAW_FIELD_RE.match(line):
            continue
        for target in _RAW_FIELD_LINK_RE.findall(line):
            path = article.absolute().parent / target
            links.append(
                RawLink(
                    target=target,
                    resolved=path.resolve(),
                    line=number,
                    in_raw=finder.is_in_raw(path),
                )
            )
    return links


def _no_material_paths(log: Path) -> set[str]:
    """Raw Sources the skill's log records as adding no material, by path from the Wiki root."""
    if not log.is_file():
        return set()
    text = log.read_text("utf-8", errors="replace")
    return {
        match[1].strip("`,;.")
        for _, line in prose_lines(text)
        if (match := _NO_MATERIAL_RE.match(line))
    }


def _load_raw_source(path: Path, root: Path, no_material: set[str]) -> RawSource:
    try:
        text = path.read_text("utf-8")
    except UnicodeDecodeError as error:
        raise UnreadableWikiFileError(f"{path} is not UTF-8") from error
    relative = path.relative_to(root.absolute()).as_posix()
    return RawSource(
        path=relative,
        resolved=path.resolve(),
        body="\n".join(line for _, line in parse_document(text).body),
        logged_no_material=relative in no_material,
    )


def _load_article(path: Path, root: Path, finder: _RawLinkFinder) -> Article:
    try:
        text = path.read_text("utf-8")
    except UnicodeDecodeError as error:
        raise UnreadableWikiFileError(f"{path} is not UTF-8") from error
    header = [(number, line.strip()) for number, line in header_lines(text)]
    field_links = _raw_field_links(path, header, finder)
    other_links = finder.raw_links(
        path, text, skip_path_links_on={link.line for link in field_links}
    )
    return Article(
        path=path.relative_to(root).as_posix(),
        text=text,
        raw_links=tuple(sorted([*field_links, *other_links], key=lambda link: link.line)),
        archived=any(_ARCHIVED_RE.match(line) for _, line in header),
        updated=_updated(header),
    )


def _updated(header: list[tuple[int, str]]) -> str | None:
    dates = {match[1]: match[2] for _, line in header if (match := _DATE_FIELD_RE.match(line))}
    return dates.get("Updated", dates.get("Archived"))


def load_wiki(root: Path, layout: Layout = DEFAULT_LAYOUT) -> Wiki:
    wiki_dir = root / layout.wiki_dir
    finder = _RawLinkFinder(root, layout.raw_dir)
    articles = tuple(
        _load_article(path, root, finder)
        for path in sorted(wiki_dir.rglob("*.md"))
        if path.is_file() and path.relative_to(wiki_dir).as_posix() not in _SKIP_FILES
    )
    no_material = _no_material_paths(wiki_dir / "log.md")
    return Wiki(
        root=root,
        articles=articles,
        raw_sources=tuple(
            _load_raw_source(path, root, no_material) for path in finder.raw_source_files
        ),
        index=load_index(root, layout.wiki_dir, [article.path for article in articles]),
    )
