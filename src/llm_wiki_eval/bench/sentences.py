"""Finds the sentences of an Article that a fault can be planted in."""

import re
from dataclasses import dataclass

from llm_wiki_eval.wiki import Article
from llm_wiki_eval.wiki.document import frontmatter_lines, parse_document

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
