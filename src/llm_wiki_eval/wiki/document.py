"""Splits a Markdown document the way upstream's evidence checker does.

Ported from `scripts/check_evidence.py` in Astro-Han/karpathy-llm-wiki (MIT,
Copyright (c) 2026 Yuhan Lei). See docs/adr/0001.
"""

import re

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


def header_lines(text: str) -> list[tuple[int, str]]:
    """The metadata header, as (line number, line) pairs.

    It is the blockquote immediately after the first H1 outside a fence. A fence
    before the blockquote starts ends the header; a fence inside it is skipped.
    """
    header: list[tuple[int, str]] = []
    seen_title = False
    open_fence: str | None = None

    for number, line in enumerate(text.splitlines(), start=1):
        if open_fence:
            if _closes(line, open_fence):
                open_fence = None
            continue
        opener = _fence_opener(line)
        if opener:
            if seen_title and not header:
                break
            open_fence = opener
        elif not seen_title:
            seen_title = line.startswith("# ")
        elif line.strip().startswith(">"):
            header.append((number, line))
        elif header or line.strip():
            break

    return header
