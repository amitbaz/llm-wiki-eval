"""Finds the Raw Links of each Article, following docs/adr/0004.

Article listing and `Raw:` field parsing are ported from `scripts/check_evidence.py` in
Astro-Han/karpathy-llm-wiki (MIT, Copyright (c) 2026 Yuhan Lei). See docs/adr/0001.
"""

import re
from dataclasses import dataclass
from pathlib import Path
from urllib.parse import unquote

from llm_wiki_eval.wiki.document import header_lines, prose_lines

_SKIP_FILES = {"index.md", "log.md"}
_RAW_FIELD_RE = re.compile(r"^>\s*Raw:")
_RAW_FIELD_LINK_RE = re.compile(r"\(([^)]+\.md)[^)]*\)")
_ARCHIVED_RE = re.compile(r"^>\s*Archived:")
_CODE_SPAN_RE = re.compile(r"(`+).*?\1")
_INLINE_LINK_RE = re.compile(r"\]\(\s*(<[^>\n]*>|[^)\s]+)")
_REFERENCE_RE = re.compile(r"^ {0,3}\[[^\]]+\]:\s*(<[^>\n]*>|\S+)")
_SCHEME_RE = re.compile(r"^[A-Za-z][A-Za-z0-9+.-]*:")
_WIKILINK_RE = re.compile(r"\[\[([^\]|#\n]+)[^\]\n]*\]\]")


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
    return unquote(re.split(r"[#?]", target, maxsplit=1)[0])


class _LinkReader:
    def __init__(self, root: Path, raw_dir: Path) -> None:
        self._raw_dir = (root / raw_dir).resolve()
        files = sorted(self._raw_dir.rglob("*.md")) if self._raw_dir.is_dir() else []
        self._raw_files = [
            (file, f"{raw_dir.as_posix()}/{file.relative_to(self._raw_dir).as_posix()}")
            for file in files
            if file.is_file()
        ]
        """Each Raw Source with its path from the Wiki root."""

    def _into_raw(self, article: Path, target: str, line: int) -> RawLink | None:
        """A path link counts when it points to a `.md` file in the raw folder."""
        path = _path_of(target)
        if not path or _SCHEME_RE.match(path) or not path.endswith(".md"):
            return None
        resolved = (article.parent / path).resolve()
        if not resolved.is_relative_to(self._raw_dir):
            return None
        return RawLink(target=target, resolved=resolved, line=line)

    def _wikilinked(self, wikilink: str, name: str, line: int) -> list[RawLink]:
        """A wikilink names a Raw Source by its file name, or by the end of its path."""
        name = name.strip()
        if not name.endswith(".md"):
            name += ".md"
        return [
            RawLink(target=wikilink, resolved=file, line=line)
            for file, path in self._raw_files
            if path == name or path.endswith(f"/{name}")
        ]

    def raw_links(self, article: Path, text: str, *, skip_path_links_on: set[int]) -> list[RawLink]:
        links: list[RawLink] = []
        for number, line in prose_lines(text):
            prose = _CODE_SPAN_RE.sub("", line)
            if number not in skip_path_links_on:
                for target in [*_INLINE_LINK_RE.findall(prose), *_REFERENCE_RE.findall(prose)]:
                    link = self._into_raw(article, target, number)
                    if link:
                        links.append(link)
            for match in _WIKILINK_RE.finditer(prose):
                links.extend(self._wikilinked(match[0], match[1], number))
        return links


def _raw_field_links(article: Path, text: str) -> list[RawLink]:
    """Links in a `Raw:` field declare a source, so they count wherever they point."""
    return [
        RawLink(target=target, resolved=(article.parent / target).resolve(), line=number)
        for number, line in header_lines(text)
        if _RAW_FIELD_RE.match(line.strip())
        for target in _RAW_FIELD_LINK_RE.findall(line)
    ]


def _load_article(path: Path, root: Path, reader: _LinkReader) -> Article:
    try:
        text = path.read_text("utf-8")
    except UnicodeDecodeError as error:
        raise UnreadableArticleError(f"{path} is not UTF-8") from error
    field_links = _raw_field_links(path, text)
    other_links = reader.raw_links(
        path, text, skip_path_links_on={link.line for link in field_links}
    )
    return Article(
        path=path.relative_to(root).as_posix(),
        raw_links=tuple(sorted([*field_links, *other_links], key=lambda link: link.line)),
        archived=any(_ARCHIVED_RE.match(line.strip()) for _, line in header_lines(text)),
    )


def load_wiki(root: Path, layout: Layout = DEFAULT_LAYOUT) -> Wiki:
    wiki_dir = root / layout.wiki_dir
    reader = _LinkReader(root, layout.raw_dir)
    articles = tuple(
        _load_article(path, root, reader)
        for path in sorted(wiki_dir.rglob("*.md"))
        if path.is_file() and path.relative_to(wiki_dir).as_posix() not in _SKIP_FILES
    )
    return Wiki(root=root, articles=articles)
