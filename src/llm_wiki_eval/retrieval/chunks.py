"""Splits a Raw Source into its lead (title, metadata header) and the chunks of its body."""

from collections.abc import Iterator
from dataclasses import dataclass

from llm_wiki_eval.wiki.document import blocks

CHUNKER_VERSION = "2"
"""Bump when chunking, or what is indexed, changes, so cached chunks are rebuilt."""
CHUNK_CHARS = 1000
"""Chunks are packed up to about this many characters; one longer word stays whole."""


@dataclass(frozen=True)
class Chunked:
    lead: str
    """Frontmatter, title and metadata header: context every passage of the Raw Source needs."""
    chunks: tuple[str, ...]


def _is_lead(block: str, first: bool) -> bool:
    lines = block.splitlines()
    return (
        (first and lines[0].rstrip() == "---")
        or lines[0].startswith("# ")
        or all(line.lstrip().startswith(">") for line in lines)
    )


def _words(line: str) -> Iterator[str]:
    """A line too long for one chunk, as runs of whole words that fit."""
    run: list[str] = []
    size = 0
    for word in line.split():
        if run and size + 1 + len(word) > CHUNK_CHARS:
            yield " ".join(run)
            run, size = [], 0
        size += len(word) + (1 if run else 0)
        run.append(word)
    if run:
        yield " ".join(run)


def _units(block: str) -> Iterator[str]:
    if len(block) <= CHUNK_CHARS:
        yield block
        return
    for line in block.splitlines():
        if len(line) <= CHUNK_CHARS:
            if line.strip():
                yield line
        else:
            yield from _words(line)


def chunk(text: str) -> Chunked:
    parts = blocks(text)
    lead: list[str] = []
    while parts and _is_lead(parts[0], first=not lead):
        lead.append(parts.pop(0))
    chunks: list[str] = []
    current: list[str] = []
    size = 0
    for unit in (unit for part in parts for unit in _units(part)):
        if current and size + 2 + len(unit) > CHUNK_CHARS:
            chunks.append("\n\n".join(current))
            current, size = [], 0
        size += len(unit) + (2 if current else 0)
        current.append(unit)
    if current:
        chunks.append("\n\n".join(current))
    return Chunked(lead="\n\n".join(lead), chunks=tuple(chunks))
