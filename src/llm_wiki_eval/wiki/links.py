"""Finds the links on one line of Markdown prose."""

import re
from urllib.parse import unquote

_CODE_SPAN_RE = re.compile(r"(`+).*?\1")
_INLINE_LINK_RE = re.compile(r"\]\(\s*(<[^>\n]*>|[^)\s]+)")
_REFERENCE_RE = re.compile(r"^ {0,3}\[[^\]]+\]:\s*(<[^>\n]*>|\S+)")
_SCHEME_RE = re.compile(r"^[A-Za-z][A-Za-z0-9+.-]*:")
WIKILINK_RE = re.compile(r"\[\[([^\]|#^\\\n]+)[^\]\n]*\]\]")
"""Group 1 is the linked name, without alias, heading or block reference."""
_FRAGMENT_RE = re.compile(r"[#?]")


def without_code(line: str) -> str:
    return _CODE_SPAN_RE.sub("", line)


def path_links(prose: str) -> list[str]:
    """Inline and reference link targets, as written, on a line without code spans."""
    return [*_INLINE_LINK_RE.findall(prose), *_REFERENCE_RE.findall(prose)]


def markdown_file_of(target: str) -> str | None:
    """The local `.md` file a link target points to, unescaped and without fragment or query."""
    if target.startswith("<") and target.endswith(">"):
        target = target[1:-1]
    path = unquote(_FRAGMENT_RE.split(target, maxsplit=1)[0])
    if not path or _SCHEME_RE.match(path) or not path.endswith(".md"):
        return None
    return path
