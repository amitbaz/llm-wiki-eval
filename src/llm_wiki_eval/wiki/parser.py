"""Finds the Raw Links of each Article, following docs/adr/0004.

Article listing and `Raw:` field parsing are ported from `scripts/check_evidence.py` in
Astro-Han/karpathy-llm-wiki (MIT, Copyright (c) 2026 Yuhan Lei). See docs/adr/0001.
"""

import os
import re
from dataclasses import dataclass
from pathlib import Path
from urllib.parse import unquote

from llm_wiki_eval.wiki.document import frontmatter_lines, header_lines, prose_lines

_SKIP_FILES = {"index.md", "log.md"}
_RAW_FIELD_RE = re.compile(r"^>\s*Raw:")
_RAW_FIELD_LINK_RE = re.compile(r"\(([^)]+\.md)[^)]*\)")
_ARCHIVED_RE = re.compile(r"^>\s*Archived:")
_CODE_SPAN_RE = re.compile(r"(`+).*?\1")
_INLINE_LINK_RE = re.compile(r"\]\(\s*(<[^>\n]*>|[^)\s]+)")
_REFERENCE_RE = re.compile(r"^ {0,3}\[[^\]]+\]:\s*(<[^>\n]*>|\S+)")
_SCHEME_RE = re.compile(r"^[A-Za-z][A-Za-z0-9+.-]*:")
_WIKILINK_RE = re.compile(r"\[\[([^\]|#^\\\n]+)[^\]\n]*\]\]")
_FRONTMATTER_PATH_RE = re.compile(r"""(?:^|[\s"',\[])([^\s"',\[\]()<>]+\.md)(?=$|[\s"',\]])""")
_FRAGMENT_RE = re.compile(r"[#?]")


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


@dataclass(frozen=True)
class Article:
    path: str
    """Relative to the Wiki root."""
    raw_links: tuple[RawLink, ...]
    archived: bool


@dataclass(frozen=True)
class Wiki:
    root: Path
    articles: tuple[Article, ...]


class UnreadableArticleError(Exception):
    pass


def _path_of(target: str) -> str:
    """The file part of a link target: no angle brackets, fragment or query, and unescaped."""
    if target.startswith("<") and target.endswith(">"):
        target = target[1:-1]
    return unquote(_FRAGMENT_RE.split(target, maxsplit=1)[0])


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

    def _is_in_raw(self, path: Path) -> bool:
        lexical = Path(os.path.normpath(path))
        return lexical.is_relative_to(self._raw_dir) or path.resolve().is_relative_to(
            self._resolved_raw_dir
        )

    def _path_link(self, bases: list[Path], target: str, line: int) -> RawLink | None:
        """A path link counts when it points to a `.md` file in the raw folder.

        `/` starts a path from the Wiki root; otherwise each base folder is tried in turn.
        """
        path = _path_of(target)
        if not path or _SCHEME_RE.match(path) or not path.endswith(".md"):
            return None
        if path.startswith("/"):
            bases, path = [self._root], path.lstrip("/")
        for base in bases:
            candidate = base / path
            if self._is_in_raw(candidate):
                return RawLink(target=target, resolved=candidate.resolve(), line=line)
        return None

    def _wikilinked(self, wikilink: str, name: str, line: int) -> list[RawLink]:
        """A wikilink names Raw Sources by file name, or by the end of their path, in any case."""
        name = name.strip().lower()
        if not name.endswith(".md"):
            name += ".md"
        return [
            RawLink(target=wikilink, resolved=file, line=line)
            for file, path in self._raw_sources
            if path == name or path.endswith(f"/{name}")
        ]

    def raw_links(self, article: Path, text: str, *, skip_path_links_on: set[int]) -> list[RawLink]:
        folder = article.absolute().parent
        links: list[RawLink] = []
        for number, line in prose_lines(text):
            prose = _CODE_SPAN_RE.sub("", line)
            if number not in skip_path_links_on:
                for target in [*_INLINE_LINK_RE.findall(prose), *_REFERENCE_RE.findall(prose)]:
                    link = self._path_link([folder], target, number)
                    if link:
                        links.append(link)
            for match in _WIKILINK_RE.finditer(prose):
                links.extend(self._wikilinked(match[0], match[1], number))
        # Frontmatter often holds bare paths, written from the Article or from the Wiki root.
        for number, line in frontmatter_lines(text):
            for target in _FRONTMATTER_PATH_RE.findall(_WIKILINK_RE.sub("", line)):
                link = self._path_link([folder, self._root], target, number)
                if link:
                    links.append(link)
        return links


def _raw_field_links(article: Path, header: list[tuple[int, str]]) -> list[RawLink]:
    """Links in a `Raw:` field declare a source, so they count wherever they point."""
    return [
        RawLink(target=target, resolved=(article.parent / target).resolve(), line=number)
        for number, line in header
        if _RAW_FIELD_RE.match(line)
        for target in _RAW_FIELD_LINK_RE.findall(line)
    ]


def _load_article(path: Path, root: Path, finder: _RawLinkFinder) -> Article:
    try:
        text = path.read_text("utf-8")
    except UnicodeDecodeError as error:
        raise UnreadableArticleError(f"{path} is not UTF-8") from error
    header = [(number, line.strip()) for number, line in header_lines(text)]
    field_links = _raw_field_links(path, header)
    other_links = finder.raw_links(
        path, text, skip_path_links_on={link.line for link in field_links}
    )
    return Article(
        path=path.relative_to(root).as_posix(),
        raw_links=tuple(sorted([*field_links, *other_links], key=lambda link: link.line)),
        archived=any(_ARCHIVED_RE.match(line) for _, line in header),
    )


def load_wiki(root: Path, layout: Layout = DEFAULT_LAYOUT) -> Wiki:
    wiki_dir = root / layout.wiki_dir
    finder = _RawLinkFinder(root, layout.raw_dir)
    articles = tuple(
        _load_article(path, root, finder)
        for path in sorted(wiki_dir.rglob("*.md"))
        if path.is_file() and path.relative_to(wiki_dir).as_posix() not in _SKIP_FILES
    )
    return Wiki(root=root, articles=articles)
