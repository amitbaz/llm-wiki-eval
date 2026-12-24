"""Finds the Raw Links of each Article, following docs/adr/0004 and docs/adr/0012.

Article listing and `Raw:` field parsing are ported from `scripts/check_evidence.py` in
Astro-Han/karpathy-llm-wiki (MIT, Copyright (c) 2026 Yuhan Lei). See docs/adr/0001.
"""

import os
import re
from dataclasses import dataclass
from enum import StrEnum
from pathlib import Path

from llm_wiki_eval.wiki.document import (
    Line,
    frontmatter_lines,
    header_lines,
    parse_document,
    prose_lines,
)
from llm_wiki_eval.wiki.files import NOT_ARTICLES, read_markdown
from llm_wiki_eval.wiki.index import Index, load_index
from llm_wiki_eval.wiki.links import (
    WIKILINK_RE,
    balanced_pattern,
    link_lines,
    markdown_file_of,
    path_links,
    without_code,
)
from llm_wiki_eval.wiki.source_pages import SourcePages

_RAW_FIELD_RE = re.compile(r"^>\s*Raw:")
_RAW_FIELD_LINK_RE = re.compile(
    rf"\((?!<)({balanced_pattern(r'[^()]')}+?\.md|[^)\]]+?\.md)(?=[\s#?)])(?=[^)]*\))"
)
"""As upstream reads the field: the path may hold spaces and is not unescaped."""
_ARCHIVED_RE = re.compile(r"^>\s*Archived:")
_DATE_FIELD_RE = re.compile(r"^>\s*(Updated|Archived):\s*(\d{4}-\d{2}-\d{2})")
_FRONTMATTER_PATH_RE = re.compile(
    rf"""(?:^|[\s"',\[])({balanced_pattern(r'''[^\s"',\[\]()<>]''')}+\.md)(?=$|[\s"',\]])"""
)
_STATUS_RE = re.compile(r"^\s*>\s*(?:\*\*)?Status:\s*(Disputed|Outdated)\b", re.IGNORECASE)
_HEADING_RE = re.compile(r"^\s{0,3}#{1,6}\s")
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


class StatusKind(StrEnum):
    DISPUTED = "disputed"
    OUTDATED = "outdated"


@dataclass(frozen=True)
class StatusBlock:
    """A `> **Status: Disputed**` or `> **Status: Outdated**` blockquote in an Article's body.

    The karpathy-llm-wiki skill places one directly beneath the paragraph it annotates.
    """

    kind: StatusKind
    lines: tuple[int, int]
    """Its first and last line."""
    annotated: tuple[int, int] | None
    """The first and last line of the paragraph directly above it, which it annotates; None
    when a heading or the start of the body is directly above it."""

    def covers(self, line: int) -> bool:
        first = self.annotated[0] if self.annotated else self.lines[0]
        return first <= line <= self.lines[1]


@dataclass(frozen=True)
class Article:
    path: str
    """Relative to the Wiki root."""
    text: str
    raw_links: tuple[RawLink, ...]
    archived: bool
    updated: str | None
    """The date in the `Updated:` field, or `Archived:` for an archived Article."""
    status_blocks: tuple[StatusBlock, ...] = ()

    def block_at(self, line: int) -> str:
        """The run of lines between blank lines that holds the line, such as its paragraph."""
        lines = self.text.splitlines()
        start = end = line - 1
        while start > 0 and lines[start - 1].strip():
            start -= 1
        while end + 1 < len(lines) and lines[end + 1].strip():
            end += 1
        return "\n".join(lines[start : end + 1])

    def disputed(self, line: int) -> bool:
        """Whether a `Status: Disputed` block covers the line: the block itself, or the
        paragraph directly above it."""
        return any(
            block.kind is StatusKind.DISPUTED and block.covers(line) for block in self.status_blocks
        )


@dataclass(frozen=True)
class RawSource:
    path: str
    """Relative to the Wiki root."""
    resolved: Path
    text: str
    """The whole file, as the judge reads it: title, metadata header and code carry facts too."""
    logged_no_material: bool
    """The log records that its ingest added no material, so no Article needs to link to it."""


@dataclass(frozen=True)
class Wiki:
    root: Path
    articles: tuple[Article, ...]
    raw_sources: tuple[RawSource, ...]
    index: Index | None


class _RawLinkFinder:
    """Finds the links from one Article's text into the raw folder (docs/adr/0004)."""

    def __init__(self, root: Path, raw_dir: Path) -> None:
        self._root = root.absolute()
        self._raw_dir = self._root / raw_dir
        self._resolved_raw_dir = self._raw_dir.resolve()
        self._raw_dir_name = raw_dir.as_posix()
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

    def raw_source_paths(self) -> dict[str, Path]:
        """Each Raw Source by its path from the Wiki root, in its own letter case."""
        return {
            f"{self._raw_dir_name}/{file.relative_to(self._raw_dir).as_posix()}": file
            for file in self.raw_source_files
        }

    def is_in_raw(self, path: Path) -> bool:
        lexical = Path(os.path.normpath(path))
        return lexical.is_relative_to(self._raw_dir) or path.resolve().is_relative_to(
            self._resolved_raw_dir
        )

    def path_link(
        self, bases: list[Path], target: str, line: int, *, declared: bool = False
    ) -> RawLink | None:
        """A path link counts when it points to a `.md` file in the raw folder.

        `/` starts a path from the Wiki root; otherwise each base folder is tried in turn.
        A declared source counts wherever it points.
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
        if declared:
            return RawLink(
                target=target, resolved=(bases[0] / path).resolve(), line=line, in_raw=False
            )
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
        frontmatter = frontmatter_lines(text)
        in_frontmatter = {number for number, _ in frontmatter}
        links: list[RawLink] = []
        for number, line in link_lines(text):
            prose = without_code(line)
            if number not in skip_path_links_on:
                for target in path_links(prose, bare_angle_links=number not in in_frontmatter):
                    link = self.path_link([folder], target, number)
                    if link:
                        links.append(link)
            for match in WIKILINK_RE.finditer(prose):
                links.extend(self._wikilinked(match[0], match[1], number))
        # Frontmatter often holds bare paths, written from the Article or from the Wiki root.
        for number, line in frontmatter:
            for target in _FRONTMATTER_PATH_RE.findall(WIKILINK_RE.sub("", line)):
                link = self.path_link([folder, self._root], target, number)
                if link:
                    links.append(link)
        return links


def _raw_field_links(article: Path, text: str, finder: _RawLinkFinder) -> list[RawLink]:
    """Links in a `Raw:` field declare a source, so they count wherever they point."""
    folder = article.absolute().parent
    header = {number for number, _ in header_lines(text)}
    links: list[RawLink] = []
    for number, line in link_lines(text):
        line = line.strip()
        if number not in header or not _RAW_FIELD_RE.match(line):
            continue
        for target in _RAW_FIELD_LINK_RE.findall(line):
            path = folder / target
            links.append(
                RawLink(
                    target=target,
                    resolved=path.resolve(),
                    line=number,
                    in_raw=finder.is_in_raw(path),
                )
            )
        for target in path_links(without_code(line)):
            if target.startswith("<"):
                link = finder.path_link([folder], target, number, declared=True)
                if link:
                    links.append(link)
    return links


def _status_blocks(text: str) -> tuple[StatusBlock, ...]:
    """The Status blocks in the body, outside fenced code, with the block each annotates."""
    body = parse_document(text).body
    body_lines = {number for number, _ in body}
    lines = text.splitlines()
    found: list[StatusBlock] = []
    for index, (number, line) in enumerate(body):
        match = _STATUS_RE.match(line)
        if not match or (index and body[index - 1][0] == number - 1 and _is_quote(body[index - 1])):
            continue
        last = number
        while last + 1 in body_lines and lines[last].lstrip().startswith(">"):
            last += 1
        found.append(
            StatusBlock(
                kind=StatusKind(match[1].lower()),
                lines=(number, last),
                annotated=_block_above(lines, body_lines, number),
            )
        )
    return tuple(found)


def _is_quote(line: Line) -> bool:
    return line[1].lstrip().startswith(">")


def _block_above(lines: list[str], body: set[int], number: int) -> tuple[int, int] | None:
    """The run of non-blank body lines above line `number`, past any blank lines.

    None when a heading, fenced code, the metadata header or the start of the file is there.
    """

    def text(line: int) -> str | None:
        """The line, if it can be part of the paragraph a Status block annotates."""
        if line not in body or _HEADING_RE.match(lines[line - 1]):
            return None
        return lines[line - 1]

    last = number - 1
    while last in body and not lines[last - 1].strip():
        last -= 1
    if not text(last):
        return None
    first = last
    while (above := text(first - 1)) and above.strip():
        first -= 1
    return (first, last)


def _no_material_paths(log: Path) -> set[str]:
    """Raw Sources the skill's log records as adding no material, by path from the Wiki root."""
    if not log.is_file():
        return set()
    text = read_markdown(log)
    return {
        match[1].strip("`,;.")
        for _, line in prose_lines(text)
        if (match := _NO_MATERIAL_RE.match(line))
    }


def _load_raw_source(path: Path, root: Path, no_material: set[str]) -> RawSource:
    text = read_markdown(path)
    relative = path.relative_to(root.absolute()).as_posix()
    return RawSource(
        path=relative,
        resolved=path.resolve(),
        text=text,
        logged_no_material=relative in no_material,
    )


def _source_page_links(
    path: Path, text: str, source_pages: SourcePages, found: list[RawLink]
) -> list[RawLink]:
    """A source page's name of its Raw Source, and the links to source pages, as Raw Links.

    A source page that already links to its Raw Source gets no second Raw Link to it.
    """
    own = source_pages.own_link(path)
    linked = {link.resolved for link in found}
    seen = {(link.target, link.line, link.resolved) for link in found}
    links: list[RawLink] = []
    for link in [*([own] if own else []), *source_pages.links(path, text)]:
        key = (link.target, link.line, link.raw_source.resolve())
        if key in seen or (link is own and key[2] in linked):
            continue
        seen.add(key)
        links.append(RawLink(target=link.target, resolved=key[2], line=link.line))
    return links


def _load_article(
    path: Path, root: Path, finder: _RawLinkFinder, source_pages: SourcePages
) -> Article:
    text = read_markdown(path)
    header = [(number, line.strip()) for number, line in header_lines(text)]
    field_links = _raw_field_links(path, text, finder)
    other_links = finder.raw_links(
        path, text, skip_path_links_on={link.line for link in field_links}
    )
    found = [*field_links, *other_links]
    found += _source_page_links(path, text, source_pages, found)
    return Article(
        path=path.relative_to(root).as_posix(),
        text=text,
        raw_links=tuple(sorted(found, key=lambda link: link.line)),
        archived=any(_ARCHIVED_RE.match(line) for _, line in header),
        updated=_updated(header),
        status_blocks=_status_blocks(text),
    )


def _updated(header: list[Line]) -> str | None:
    dates = {match[1]: match[2] for _, line in header if (match := _DATE_FIELD_RE.match(line))}
    return dates.get("Updated", dates.get("Archived"))


def load_wiki(root: Path, layout: Layout = DEFAULT_LAYOUT) -> Wiki:
    wiki_dir = root / layout.wiki_dir
    finder = _RawLinkFinder(root, layout.raw_dir)
    pages = [
        path
        for path in sorted(wiki_dir.rglob("*.md"))
        if path.is_file() and path.relative_to(wiki_dir).as_posix() not in NOT_ARTICLES
    ]
    source_pages = SourcePages(root, wiki_dir, pages, finder.raw_source_paths())
    articles = tuple(_load_article(path, root, finder, source_pages) for path in pages)
    no_material = _no_material_paths(wiki_dir / "log.md")
    return Wiki(
        root=root,
        articles=articles,
        raw_sources=tuple(
            _load_raw_source(path, root, no_material) for path in finder.raw_source_files
        ),
        index=load_index(root, layout.wiki_dir, [article.path for article in articles]),
    )
