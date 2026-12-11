"""Article listing and Raw field parsing follow upstream's evidence checker.

Ported from `scripts/check_evidence.py` in Astro-Han/karpathy-llm-wiki (MIT,
Copyright (c) 2026 Yuhan Lei). See docs/adr/0001.
"""

import re
from dataclasses import dataclass
from pathlib import Path

from llm_wiki_eval.wiki.document import header_lines

_SKIP_FILES = {"index.md", "log.md"}
_RAW_FIELD_RE = re.compile(r"^>\s*Raw:")
_RAW_LINK_RE = re.compile(r"\(([^)]+\.md)[^)]*\)")
_ARCHIVED_RE = re.compile(r"^>\s*Archived:")


@dataclass(frozen=True)
class RawLink:
    target: str
    """As written in the Article."""
    resolved: Path
    """`target` resolved against the Article's folder."""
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


def _load_article(path: Path, root: Path) -> Article:
    try:
        text = path.read_text("utf-8")
    except UnicodeDecodeError as error:
        raise UnreadableArticleError(f"{path} is not UTF-8") from error
    header = [(number, line.strip()) for number, line in header_lines(text)]
    return Article(
        path=path.relative_to(root).as_posix(),
        raw_links=tuple(
            RawLink(target=target, resolved=(path.parent / target).resolve(), line=number)
            for number, line in header
            if _RAW_FIELD_RE.match(line)
            for target in _RAW_LINK_RE.findall(line)
        ),
        archived=any(_ARCHIVED_RE.match(line) for _, line in header),
    )


def load_wiki(root: Path) -> Wiki:
    wiki_dir = root / "wiki"
    articles = tuple(
        _load_article(path, root)
        for path in sorted(wiki_dir.rglob("*.md"))
        if path.is_file() and path.relative_to(wiki_dir).as_posix() not in _SKIP_FILES
    )
    return Wiki(root=root, articles=articles)
