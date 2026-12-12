"""Finds the links in a Markdown document."""

import re
from urllib.parse import unquote

from markdown_it import MarkdownIt

from llm_wiki_eval.wiki.document import Line, frontmatter_lines

_BLOCK_PARSER = MarkdownIt("commonmark").disable("inline")
"""Finds blocks only: telling indented code from list content needs all of CommonMark's rules."""
_NOT_A_COMMENT = r"(?P<keep>\\[<`]|(?P<ticks>`+).*?(?P=ticks))"
"""Escaped characters and code spans, whose text opens no comment."""
_INLINE_COMMENT_RE = re.compile(_NOT_A_COMMENT + r"|<!--(?:-?>|.*?-->)", re.DOTALL)
"""An unclosed `<!--` within a paragraph is plain text."""
_BLOCK_COMMENT_RE = re.compile(_INLINE_COMMENT_RE.pattern + r"|<!--.*", re.DOTALL)
"""A comment that starts a block hides the rest of the block when it is never closed."""

_CODE_SPAN_RE = re.compile(r"(`+).*?\1")


def balanced_pattern(char_pattern: str) -> str:
    """Matches one character, or a bracketed run of them, nested up to four deep."""
    pattern = char_pattern
    for _ in range(4):
        pattern = rf"(?:{char_pattern}|(?<!\\)\({pattern}*\))"
    return pattern


_LINK_RE = re.compile(
    r"\]\(\s*(?:(?P<angled><[^>\n]*>)"  # [text](<target>)
    # [text](target), cut at the first `)` when its brackets are not balanced
    rf"|(?P<inline>{balanced_pattern(r'[^()\s]')}+(?=\s*\)|\s+[\"'(])|[^)\s]+))"
    r"|^ {0,3}\[[^\]]+\]:\s*(?P<reference><[^>\n]*>)"  # [label]: <target>
    r"|(?P<bare><[^<>\s]+>)"  # <target>
)
_PLAIN_REFERENCE_RE = re.compile(r"^ {0,3}\[[^\]]+\]:\s*([^<\s]\S*)")
"""`[label]: target`. Apart from `_LINK_RE`, as a footnote has the same shape and can hold links."""
_SCHEME_RE = re.compile(r"^[A-Za-z][A-Za-z0-9+.-]*:")
WIKILINK_RE = re.compile(r"\[\[([^\]|#^\\\n]+)[^\]\n]*\]\]")
"""Group 1 is the linked name, without alias, heading or block reference."""
_FRAGMENT_RE = re.compile(r"[#?]")


def _without_comments(lines: list[str], comment: re.Pattern[str]) -> list[str]:
    def keep_code(match: re.Match[str]) -> str:
        return match[0] if match["keep"] else " " + "\n" * match[0].count("\n")

    return comment.sub(keep_code, "\n".join(lines)).split("\n")


def link_lines(text: str) -> list[Line]:
    """The lines that can hold links: outside code blocks, with HTML comments cut out."""
    lines = text.splitlines()
    frontmatter = frontmatter_lines(text)
    # Frontmatter is not Markdown, so it is hidden from the parser and kept as it is.
    body_start = frontmatter[-1][0] + 1 if frontmatter else 0
    code: set[int] = set()
    for token in _BLOCK_PARSER.parse("\n".join([*[""] * body_start, *lines[body_start:]])):
        if token.map is None:
            continue
        start, end = token.map
        if token.type in {"fence", "code_block"}:
            code.update(range(start, end))
        elif token.type in {"inline", "html_block"}:
            is_comment = token.content.lstrip().startswith("<!--") and token.type == "html_block"
            comment = _BLOCK_COMMENT_RE if is_comment else _INLINE_COMMENT_RE
            lines[start:end] = _without_comments(lines[start:end], comment)
    return [(index + 1, line) for index, line in enumerate(lines) if index not in code]


def without_code(line: str) -> str:
    return _CODE_SPAN_RE.sub("", line)


def path_links(prose: str, *, bare_angle_links: bool = True) -> list[str]:
    """Link targets, as written, on a line without code spans.

    `<target>` on its own counts too, though CommonMark wants a scheme there (docs/adr/0004).
    Frontmatter is not Markdown, so callers turn that off for its lines.
    """
    links = [
        match[match.lastgroup or 0]
        for match in _LINK_RE.finditer(prose)
        if bare_angle_links or not match["bare"]
    ]
    return [*links, *_PLAIN_REFERENCE_RE.findall(prose)]


def markdown_file_of(target: str) -> str | None:
    """The local `.md` file a link target points to, unescaped and without fragment or query."""
    if target.startswith("<") and target.endswith(">"):
        target = target[1:-1]
    path = unquote(_FRAGMENT_RE.split(target, maxsplit=1)[0])
    if not path or _SCHEME_RE.match(path) or not path.endswith(".md"):
        return None
    return path
