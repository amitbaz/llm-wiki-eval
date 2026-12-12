"""Contradictions to plant: statements one linked Raw Source supports and another contradicts, which
an agent proposed and a human verified, with a verbatim quote for each side."""

from collections.abc import Iterator
from pathlib import Path, PurePosixPath
from typing import Annotated, Literal

from pydantic import Field, ValidationError

from llm_wiki_eval.bench.entries import (
    HUMAN,
    EntriesModel,
    Evidence,
    InvalidEntriesError,
    NonBlank,
    ProposedBy,
    evidence_problems,
    schema_problems,
)
from llm_wiki_eval.bench.sentences import Sentence, in_quotation, sentences
from llm_wiki_eval.wiki import Article, Wiki


class InvalidContradictionsError(InvalidEntriesError):
    """A contradictions file that cannot be trusted."""


class Contradiction(EntriesModel):
    statement: NonBlank
    """One sentence, which states the matter as settled and does not name its Raw Source."""
    article: str
    """Relative to the Wiki root."""
    after: NonBlank
    """Text that is in the Article once. The statement is planted right after it."""
    supported_by: Evidence
    contradicted_by: Evidence
    proposed_by: ProposedBy
    verified_by: str | None
    """`human` once a human has checked the entry; None until then."""


class ContradictionsDocument(EntriesModel):
    """The contents of a contradictions file. Bump `schema_version` on breaking changes."""

    schema_version: Literal[1]
    contradictions: Annotated[tuple[Contradiction, ...], Field(min_length=1)]


def read_contradictions(path: Path, wiki: Wiki) -> ContradictionsDocument:
    """The entries in a file, once its schema, every quote in it and every place to plant are
    checked against the Wiki."""
    try:
        document = ContradictionsDocument.model_validate_json(path.read_bytes(), strict=True)
    except ValidationError as error:
        raise InvalidContradictionsError(schema_problems(error, "contradictions file")) from error
    problems: list[str] = []
    seen: dict[tuple[str, str], int] = {}
    for index, entry in enumerate(document.contradictions):
        problems += [f"contradictions[{index}]: {problem}" for problem in _problems(entry, wiki)]
        first = seen.setdefault((entry.article, entry.statement), index)
        if first != index:
            problems.append(
                f"contradictions[{index}]: the same statement for {entry.article} is already in "
                f"contradictions[{first}]"
            )
    if problems:
        raise InvalidContradictionsError(tuple(problems))
    return document


def unverified_contradictions(document: ContradictionsDocument) -> list[int]:
    """The positions of the entries no human has verified."""
    return [
        index for index, entry in enumerate(document.contradictions) if entry.verified_by != HUMAN
    ]


def sentence_before(entry: Contradiction, article: Article) -> Sentence | None:
    """The sentence the statement goes after; None when `after` does not end one that it could
    follow."""
    end = article.text.index(entry.after) + len(entry.after)
    return next(
        (
            sentence
            for sentence in sentences(article)
            if sentence.end == end
            and _ends_sentence(article.text[sentence.start : end])
            and not in_quotation(article.text, sentence.block[0], end)
        ),
        None,
    )


def _ends_sentence(text: str) -> bool:
    return text.rstrip('"\u201d\u2019)]*_').endswith((".", "!", "?"))


def _problems(entry: Contradiction, wiki: Wiki) -> Iterator[str]:
    sides = {"supported_by": entry.supported_by, "contradicted_by": entry.contradicted_by}
    if "\n" in entry.statement or not _ends_sentence(entry.statement):
        yield "statement must be one line that ends like a sentence"
    if any(PurePosixPath(side.raw_source).name in entry.statement for side in sides.values()):
        yield "statement must not name its Raw Source"
    if entry.supported_by.raw_source == entry.contradicted_by.raw_source:
        yield "supported_by and contradicted_by must be two different Raw Sources"
    article = next((each for each in wiki.articles if each.path == entry.article), None)
    for field, side in sides.items():
        yield from evidence_problems(side, field, article, wiki)
    if article is None:
        yield f"{entry.article} is not an Article of the Wiki"
        return
    if entry.statement in article.text:
        yield f"statement is already in {entry.article}"
    places = article.text.count(entry.after)
    if places != 1:
        found = "not verbatim in" if not places else "in"
        times = " more than once" if places else ""
        yield f"after is {found} {entry.article}{times}: {entry.after!r}"
        return
    end = article.text.index(entry.after) + len(entry.after)
    line = article.text.count("\n", 0, end) + 1
    if any(block.covers(line) for block in article.status_blocks):
        yield f"after is covered by a Status block: {entry.after!r}"
    elif sentence_before(entry, article) is None:
        yield (
            "after must end where a sentence of prose ends, outside quotations, code and tables: "
            f"{entry.after!r}"
        )
