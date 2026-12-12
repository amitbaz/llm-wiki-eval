"""Splits an Article into sentences: all it states in prose, and those a fault can be planted in."""

import re
from collections.abc import Iterable
from dataclasses import dataclass

from llm_wiki_eval.wiki import Article
from llm_wiki_eval.wiki.document import Line, frontmatter_lines, parse_document

MASK = "\N{REPLACEMENT CHARACTER}"
_LINK_RE = re.compile(
    r"\]\([^)\n]*\)|\]\[[^\]\n]*\]|\[\^[^\]\n]*\]|\[\[[^\]\n]*\]\]|<[^>\n]*>|https?://\S+"
)
_CODE_RE = re.compile(r"(`+)[^\n]*?\1")
_COMMENT_RE = re.compile(r"<!--.*?(?:-->|\Z)", re.DOTALL)
_FENCE_RE = re.compile(r"\s*(`{3,}|~{3,})")
_LIST_ITEM_RE = re.compile(r"\s*(?:[-*+]|\d+[.)])\s+")
_NOT_PROSE_RE = re.compile(
    r"\s*(?:[>|<]|#{1,6}\s|\[[^\]]+\]:|[-=*_ ]+$)"  # quote, table, HTML, heading, reference, rule
    r"|(?: {4}|\t)"  # indented code, unless it continues a list item
)
_INDENTED_CODE_RE = re.compile(r" {4}|\t")
_TAG_RE = re.compile(r"</?[A-Za-z][^>\n]*>")
_QUOTE_RE = re.compile(r"\s*>[>\s]*")
_FOOTNOTE_RE = re.compile(r"\s*\[\^[^\]]+\]:\s*")
_CODE_FENCE_RE = re.compile(r"\s*(?:(`{3,})[^`]*|(~{3,}).*)$")
"""Unlike `_FENCE_RE`, not a line that starts with inline code in three backticks."""
_STATUS_LABEL_RE = re.compile(
    r"[*_]*Status:[*_]*\s*\w+[*_]*\s*(?:\([^)]*\))?[\s.:*_]*$", re.IGNORECASE
)
_UNSTATED_RE = re.compile(r"\||#{1,6}\s|\[[^\]]+\]:")
"""Starts a table row, a heading or a link target."""
_SENTENCE_END_RE = re.compile(
    rf"(?<!\be\.g)(?<!\bi\.e)(?<!\bvs)(?<!\bcf)[.!?][\"\u201d\u2019)\]*_]*(?=\s+[A-Z\"\u201c(\[*_`{MASK}]|\s*$)"
)


@dataclass(frozen=True)
class Sentence:
    start: int
    """First character in the Article's text."""
    end: int
    block: tuple[int, int]
    """The paragraph or list item it is in, as start and end character."""
    in_list: bool


def mask_links(text: str) -> str:
    """The text, as long as before, with link targets, footnotes, URLs and HTML tags masked."""
    return _LINK_RE.sub(lambda match: MASK * len(match[0]), text)


def mask_code(text: str) -> str:
    """The text, as long as before, with inline code masked."""
    return _CODE_RE.sub(lambda match: MASK * len(match[0]), text)


def in_quotation(text: str, start: int, position: int) -> bool:
    """Whether `position` is inside double quotes opened since `start`, the start of its block."""
    before = text[start:position]
    return before.count('"') % 2 == 1 or before.count("\u201c") > before.count("\u201d")


def _commented_lines(text: str) -> set[int]:
    """The lines an HTML comment is on."""
    return {
        line
        for match in _COMMENT_RE.finditer(text)
        for line in range(
            text.count("\n", 0, match.start()) + 1, text.count("\n", 0, match.end()) + 2
        )
    }


def line_spans(text: str) -> list[tuple[int, int]]:
    """Start and end character of each line, without its line break."""
    spans: list[tuple[int, int]] = []
    start = 0
    for line in text.splitlines(keepends=True):
        spans.append((start, start + len(line.rstrip("\r\n"))))
        start += len(line)
    return spans


def sentences(article: Article) -> list[Sentence]:
    """Sentences of paragraphs and list items, outside code, tables, quotes and frontmatter.

    Text a Status block covers is left out: a fault there would be confused with the dispute.
    """
    text = article.text
    spans = line_spans(text)
    skipped = {number for number, _ in frontmatter_lines(text)} | _commented_lines(text)
    blocks: list[tuple[int, int, bool]] = []
    previous = 0
    """The last line of the open block, 0 when none is open."""
    in_fence = False
    """In fenced code indented under a list item, which `parse_document` takes for prose."""
    for number, line in parse_document(text).body:
        start, end = spans[number - 1]
        continues = bool(previous) and number == previous + 1
        item = _LIST_ITEM_RE.match(line)
        previous = 0
        if _FENCE_RE.match(line):
            in_fence = not in_fence
            continue
        if (
            in_fence
            or not line.strip()
            or number in skipped
            or any(block.covers(number) for block in article.status_blocks)
        ):
            continue
        if continues and not item and not _NOT_PROSE_RE.match(line.lstrip()):
            first, _, in_list = blocks[-1]
            blocks[-1] = (first, end, in_list)
        elif item and not _NOT_PROSE_RE.match(line.lstrip()):
            blocks.append((start + item.end(), end, True))
        elif not _NOT_PROSE_RE.match(line):
            blocks.append((start + len(line) - len(line.lstrip()), end, False))
        else:
            continue
        previous = number

    return _split(text, blocks)


def _split(text: str, blocks: list[tuple[int, int, bool]]) -> list[Sentence]:
    masked = mask_code(mask_links(text))
    found: list[Sentence] = []
    for first, last, in_list in blocks:
        start = first
        ends = [first + match.end() for match in _SENTENCE_END_RE.finditer(masked[first:last])]
        for end in dict.fromkeys([*ends, last]):
            while start < end and text[start].isspace():
                start += 1
            if text[start:end].strip():
                found.append(Sentence(start, end, (first, last), in_list))
            start = end
    return found


def _without_comments(text: str, body: Iterable[Line]) -> str:
    """The text, as long as before, with closed HTML comments of the body blanked.

    A comment shown as code is not one, nor is one that is never closed.
    """
    spans = line_spans(text)
    prose = [" "] * len(text)
    for number, _ in body:
        start, end = spans[number - 1]
        prose[start:end] = text[start:end]
    visible = list(text)
    for match in re.finditer(r"<!--.*?-->", mask_code("".join(prose)), re.DOTALL):
        visible[match.start() : match.end()] = [
            char if char == "\n" else " " for char in text[match.start() : match.end()]
        ]
    return "".join(visible)


def all_sentences(article: Article) -> list[Sentence]:
    """Every sentence the Article states in its body, for an evaluator that must account for each.

    Unlike `sentences`, it also gives the text in and above `Status` blocks, other quoted text,
    footnotes, and prose on lines with HTML. Left out are the title, the metadata, headings,
    tables, code and comments.
    """
    body = parse_document(article.text).body
    spans = line_spans(article.text)
    text = _without_comments(article.text, body)
    metadata = {number for number, _ in frontmatter_lines(article.text)}
    labels = {block.lines[0] for block in article.status_blocks}
    blocks: list[tuple[int, int, bool]] = []
    previous = 0
    """The last line of the open block, 0 when none is open."""
    fence = ""
    """What closes the open fenced code, which is in a list item or quotation."""
    was_quoted = in_item = False
    for number, _ in body:
        start, end = spans[number - 1]
        continues = bool(previous) and number == previous + 1
        previous = 0
        quoted = _QUOTE_RE.match(text, start, end)
        if bool(quoted) != was_quoted:
            was_quoted, continues, in_item, fence = bool(quoted), False, False, ""
        if quoted:
            text = text[:start] + " " * len(quoted[0]) + text[quoted.end() :]
        line = text[start:end]
        if fence:
            if line.strip().startswith(fence) and not line.strip().strip(fence[0]):
                fence = ""
            continue
        if opened := _CODE_FENCE_RE.match(line):
            fence = opened[1] or opened[2]
            continue
        if number in metadata or not re.search(r"\w", line):
            continue
        item = _LIST_ITEM_RE.match(line)
        indent = len(line) - len(line.lstrip())
        if not quoted and not item and not continues:
            in_item = in_item and indent > 1
            if not in_item and _INDENTED_CODE_RE.match(line):
                continue
        marker = item or _FOOTNOTE_RE.match(line)
        first = marker.end() if marker else indent
        if _UNSTATED_RE.match(line, first) or (
            number in labels and _STATUS_LABEL_RE.match(line, first)
        ):
            continue
        in_item = in_item or bool(item)
        if continues and not marker:
            blocks[-1] = (blocks[-1][0], end, blocks[-1][2])
        else:
            blocks.append((start + first, end, in_item))
        previous = number
    return [
        sentence
        for sentence in _split(text, blocks)
        if _states(text[sentence.start : sentence.end])
    ]


def _states(sentence: str) -> bool:
    """Whether it holds a word besides link targets and HTML tags."""
    return re.search(r"\w", mask_links(_TAG_RE.sub("", sentence))) is not None
