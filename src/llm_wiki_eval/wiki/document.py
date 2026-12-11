"""Splits a Markdown document the way upstream's evidence checker does.

Ported from `scripts/check_evidence.py` in Astro-Han/karpathy-llm-wiki (MIT,
Copyright (c) 2026 Yuhan Lei). See docs/adr/0001.
"""

import re
from dataclasses import dataclass

_FENCE_OPEN_RE = re.compile(r"^ {0,3}(`{3,}|~{3,})(.*)$")
_FENCE_CLOSE_RE = re.compile(r"^ {0,3}(`{3,}|~{3,})[ \t]*$")


def _fence_opener(line: str) -> str | None:
    match = _FENCE_OPEN_RE.match(line)
    if not match:
        return None
    marker, info = match.groups()
    if marker[0] == "`" and "`" in info:
        return None
    return marker


def _closes(line: str, opener: str) -> bool:
    match = _FENCE_CLOSE_RE.match(line)
    return bool(match and match[1][0] == opener[0] and len(match[1]) >= len(opener))


def prose_lines(text: str) -> list[tuple[int, str]]:
    """The lines outside fenced code, as (line number, line) pairs."""
    prose: list[tuple[int, str]] = []
    open_fence: str | None = None

    for number, line in enumerate(text.splitlines(), start=1):
        if open_fence:
            if _closes(line, open_fence):
                open_fence = None
            continue
        opener = _fence_opener(line)
        if opener:
            open_fence = opener
        else:
            prose.append((number, line))

    return prose


def frontmatter_lines(text: str) -> list[tuple[int, str]]:
    """The YAML frontmatter between the opening `---` and the next `---` or `...`."""
    lines = text.splitlines()
    if not lines or lines[0].rstrip() != "---":
        return []
    frontmatter: list[tuple[int, str]] = []
    for number, line in enumerate(lines[1:], start=2):
        if line.rstrip() in {"---", "..."}:
            return frontmatter
        frontmatter.append((number, line))
    return []


Line = tuple[int, str]
"""A line of a document with its 1-based line number."""


@dataclass(frozen=True)
class Document:
    """A Markdown page split the way upstream does, with fenced code removed."""

    title: Line | None
    """The first H1 outside a fence."""
    header: tuple[Line, ...]
    """The metadata header: the blockquote immediately after the title.

    A fence before the blockquote starts ends the header; a fence inside it is skipped.
    """
    body: tuple[Line, ...]
    """Every other line outside a fence, including any before the title."""


def parse_document(text: str) -> Document:
    title: Line | None = None
    header: list[Line] = []
    preamble: list[Line] = []
    body: list[Line] = []
    state = "before_title"
    open_fence: str | None = None

    for number, line in enumerate(text.splitlines(), start=1):
        if open_fence:
            if _closes(line, open_fence):
                open_fence = None
            continue
        opener = _fence_opener(line)
        if opener:
            open_fence = opener
            if state == "after_title":
                state = "body"
            continue
        if state == "before_title":
            if line.startswith("# "):
                title, state = (number, line), "after_title"
            else:
                preamble.append((number, line))
        elif state in {"after_title", "header"} and line.strip().startswith(">"):
            header.append((number, line))
            state = "header"
        elif state == "after_title" and not line.strip():
            continue
        else:
            body.append((number, line))
            state = "body"

    return Document(title=title, header=tuple(header), body=(*preamble, *body))


def header_lines(text: str) -> list[Line]:
    """The metadata header, as (line number, line) pairs."""
    return list(parse_document(text).header)


def blocks(text: str) -> list[str]:
    """The blocks of a document: runs of lines between blank lines, a fenced block kept whole."""
    found: list[str] = []
    current: list[str] = []
    open_fence: str | None = None
    for line in text.splitlines():
        if open_fence:
            current.append(line)
            if _closes(line, open_fence):
                open_fence = None
            continue
        if not line.strip():
            if current:
                found.append("\n".join(current))
                current = []
            continue
        open_fence = _fence_opener(line)
        current.append(line)
    if current:
        found.append("\n".join(current))
    return found
