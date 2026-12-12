"""Finds the links in a Markdown document."""

import re
from urllib.parse import unquote

from markdown_it import MarkdownIt

from llm_wiki_eval.wiki.document import Line, frontmatter_lines

_BLOCK_PARSER = MarkdownIt("commonmark").disable("inline")
"""Finds blocks only: telling indented code from list content needs all of CommonMark's rules."""
_COMMENT_RE = re.compile(r"(`+)[^\n]*?\1|<!--(?:-?>|.*?-->)", re.DOTALL)
_COMMENT_BLOCK_RE = re.compile(_COMMENT_RE.pattern + r"|<!--.*", re.DOTALL)
"""Also matches code spans, whose text opens no comment. A comment that starts a block hides the
rest of the block when it is never closed; elsewhere an unclosed `<!--` is plain text."""

_CODE_SPAN_RE = re.compile(r"(`+).*?\1")


def balanced(char: str) -> str:
    """A pattern for one `char`, or a bracketed run of them, nested up to four deep."""
    pattern = char
    for _ in range(4):
        pattern = rf"(?:{char}|(?<!\\)\({pattern}*\))"
    return pattern


_LINK_RE = re.compile(
    rf"\]\(\s*(?:(<[^>\n]*>)|({balanced(r'[^()\s]')}+))"  # [text](target)
    r"|^ {0,3}\[[^\]]+\]:\s*(<[^>\n]*>)"  # [label]: <target>
    r"|(<[^<>\s]+>)"  # <target>
)
_REFERENCE_RE = re.compile(r"^ {0,3}\[[^\]]+\]:\s*([^<\s]\S*)")
_SCHEME_RE = re.compile(r"^[A-Za-z][A-Za-z0-9+.-]*:")
WIKILINK_RE = re.compile(r"\[\[([^\]|#^\\\n]+)[^\]\n]*\]\]")
"""Group 1 is the linked name, without alias, heading or block reference."""
_FRAGMENT_RE = re.compile(r"[#?]")


def _without_comments(lines: list[str], comment: re.Pattern[str]) -> list[str]:
    def keep_code(match: re.Match[str]) -> str:
        return match[0] if match[1] else " " + "\n" * match[0].count("\n")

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
            comment = _COMMENT_BLOCK_RE if is_comment else _COMMENT_RE
            lines[start:end] = _without_comments(lines[start:end], comment)
    return [(index + 1, line) for index, line in enumerate(lines) if index not in code]


def without_code(line: str) -> str:
    return _CODE_SPAN_RE.sub("", line)


def path_links(prose: str, *, bare_angle_links: bool = True) -> list[str]:
    """Link targets, as written, on a line without code spans.

    `<target>` on its own counts too, though CommonMark wants a scheme there (docs/adr/0004).
    """
    links = [
        match[match.lastindex or 0]
        for match in _LINK_RE.finditer(prose)
        if bare_angle_links or not match[4]
    ]
    return [*links, *_REFERENCE_RE.findall(prose)]


def markdown_file_of(target: str) -> str | None:
    """The local `.md` file a link target points to, unescaped and without fragment or query."""
    if target.startswith("<") and target.endswith(">"):
        target = target[1:-1]
    path = unquote(_FRAGMENT_RE.split(target, maxsplit=1)[0])
    if not path or _SCHEME_RE.match(path) or not path.endswith(".md"):
        return None
    return path
