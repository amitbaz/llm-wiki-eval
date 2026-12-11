"""Literal fidelity: literals an Article states that its Raw Sources do not contain verbatim.

Ported from `scripts/check_evidence.py` in Astro-Han/karpathy-llm-wiki (MIT,
Copyright (c) 2026 Yuhan Lei). See docs/adr/0001.

The set of literals is closed:
- quotes of 15+ characters (double-quoted spans and body blockquotes)
- ISO dates (YYYY-MM-DD, YYYY-MM)
- specific numbers: thousands-grouped (10,000), dotted (2.1.80, 3.14),
  suffixed (42K, 99.9%), or 4+ digits (2026)
Small plain integers and exotic forms (signs, currencies, spelled-out dates) are not checked.
"""

import re
from dataclasses import dataclass
from typing import Literal

from llm_wiki_eval.wiki.document import Line, parse_document

_NUMBER_RE = re.compile(
    r"(?:\d{1,3}(?:,\d{3})+(?:\.\d+)*(?:\s*[KMB%](?![A-Za-z]))?"
    r"|\d+(?:\.\d+)*(?:\s*[KMB%](?![A-Za-z]))?)(?![A-Za-z])"
)
_SUFFIX_RE = re.compile(r"[KMB%]$")
_DATE_RE = re.compile(r"\d{4}-\d{2}(?:-\d{2})?")
_QUOTE_RES = [re.compile(r'"([^"\n]*)"'), re.compile(r"“([^”\n]*)”")]
_METADATA_RE = re.compile(r"^>\s*(Sources?|Raw|Collected|Published|Updated|Archived):")
_STATUS_LINE_RE = re.compile(r"^>\s*\*\*Status:")
_LINK_RE = re.compile(r"\[([^\]]*)\]\(([^)]*)\)")
_CODE_SPAN_RE = re.compile(r"`[^`\n]*`")
_WHITESPACE_RE = re.compile(r"\s+")
_MIN_QUOTE = 15

Kind = Literal["quote", "date", "number"]


@dataclass(frozen=True)
class Candidate:
    """A literal an Article states, where it first appears."""

    kind: Kind
    value: str
    line: int


def normalize(text: str) -> str:
    return _WHITESPACE_RE.sub(" ", text).strip()


def _strip_noise(text: str) -> str:
    """Drops code spans and keeps only the text of links."""
    return _LINK_RE.sub(r"\1", _CODE_SPAN_RE.sub(" ", text))


def _is_specific(number: str) -> bool:
    number = number.strip()
    return bool(_SUFFIX_RE.search(number)) or "," in number or "." in number or len(number) >= 4


def _numbers_and_dates(text: str, line: int) -> list[Candidate]:
    text = _strip_noise(text)
    dates = list(_DATE_RE.finditer(text))
    candidates = [Candidate("date", match[0], line) for match in dates]
    blanked = list(text)
    for match in dates:
        blanked[match.start() : match.end()] = " " * (match.end() - match.start())
    candidates.extend(
        Candidate("number", match[0], line)
        for match in _NUMBER_RE.finditer("".join(blanked))
        if _is_specific(match[0])
    )
    return candidates


class _Extractor:
    def __init__(self) -> None:
        self.candidates: list[Candidate] = []
        self._blockquote: list[str] = []
        self._blockquote_start = 0
        self._paragraph: list[str] = []
        self._paragraph_start = 0

    def flush_blockquote(self) -> None:
        joined = normalize(" ".join(self._blockquote))
        if len(joined) >= _MIN_QUOTE:
            self.candidates.append(Candidate("quote", joined, self._blockquote_start))
        self._blockquote.clear()

    def flush_paragraph(self) -> None:
        joined = normalize(" ".join(self._paragraph))
        for quote_re in _QUOTE_RES:
            self.candidates.extend(
                Candidate("quote", match[1], self._paragraph_start)
                for match in quote_re.finditer(joined)
                if len(match[1].strip()) >= _MIN_QUOTE
            )
        self._paragraph.clear()

    def add_blockquote_line(self, number: int, content: str) -> None:
        self.flush_paragraph()
        if not self._blockquote:
            self._blockquote_start = number
        self._blockquote.append(content)
        self.candidates.extend(_numbers_and_dates(content, number))

    def add_prose_line(self, number: int, line: str) -> None:
        self.flush_blockquote()
        if not self._paragraph:
            self._paragraph_start = number
        self._paragraph.append(line)
        self.candidates.extend(_numbers_and_dates(line, number))


def _unique(candidates: list[Candidate]) -> list[Candidate]:
    """The first appearance of each literal, trimmed of surrounding punctuation."""
    seen: set[tuple[Kind, str]] = set()
    unique: list[Candidate] = []
    for candidate in candidates:
        value = candidate.value.strip().strip(".,;:()[]")
        if value and (candidate.kind, value) not in seen:
            seen.add((candidate.kind, value))
            unique.append(Candidate(candidate.kind, normalize(value), candidate.line))
    return unique


def candidates_in(article_text: str) -> list[Candidate]:
    """The literals of an Article, outside fences, metadata fields and status blocks."""
    document = parse_document(article_text)
    lines: list[Line] = [
        *([document.title] if document.title else []),
        *[line for line in document.header if not _METADATA_RE.match(line[1].strip())],
        *document.body,
    ]
    extractor = _Extractor()
    in_status_block = False
    for number, line in lines:
        stripped = line.strip()
        if _STATUS_LINE_RE.match(stripped):
            extractor.flush_blockquote()
            extractor.flush_paragraph()
            in_status_block = True
            continue
        if in_status_block:
            if stripped.startswith(">"):
                continue
            in_status_block = False
        if stripped.startswith(">"):
            extractor.add_blockquote_line(number, _strip_noise(stripped.lstrip(">").strip()))
        elif not stripped:
            extractor.flush_blockquote()
            extractor.flush_paragraph()
        else:
            extractor.add_prose_line(number, _strip_noise(line))
    extractor.flush_blockquote()
    extractor.flush_paragraph()
    return _unique(extractor.candidates)


def appears_in(evidence: str, candidate: Candidate) -> bool:
    """Whether a literal appears verbatim in normalized evidence text.

    Numbers and dates must stand on their own, while sentence punctuation may follow them.
    A month may not pass as the prefix of a full ISO date.
    """
    if candidate.kind == "quote":
        return candidate.value in evidence
    month = candidate.kind == "date" and len(candidate.value) == 7
    pattern = (
        r"(?<![\d.,])"
        + re.escape(candidate.value)
        + (r"(?!-\d{2})" if month else "")
        + r"(?![A-Za-z0-9]|[.,]\d|%)"
    )
    return re.search(pattern, evidence) is not None
