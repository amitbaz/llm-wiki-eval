"""Labeled Claims: Verdicts an agent proposed and a human verified, with verbatim evidence."""

from collections.abc import Iterator
from pathlib import Path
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
from llm_wiki_eval.checks import linked_raw_sources
from llm_wiki_eval.core import Verdict
from llm_wiki_eval.wiki import Wiki


class InvalidLabelsError(InvalidEntriesError):
    """A labels file that cannot be trusted."""


class LabeledClaim(EntriesModel):
    claim: NonBlank
    article: str
    """Relative to the Wiki root."""
    article_quote: NonBlank
    comparative: bool
    """Whether this is a Comparative Claim."""
    verdict: Verdict
    """Over all the Article's linked Raw Sources: Supported when any supports the Claim, or for a
    Comparative Claim when they support it together."""
    reason: NonBlank
    evidence: tuple[Evidence, ...]
    """May be empty only for Not Found: there is no passage to quote."""
    proposed_by: ProposedBy
    verified_by: str | None
    """`human` once a human has checked the label; None until then."""


class LabelsDocument(EntriesModel):
    """The contents of a labels file. Bump `schema_version` on breaking changes."""

    schema_version: Literal[1]
    labels: Annotated[tuple[LabeledClaim, ...], Field(min_length=1)]


def read_labels(path: Path, wiki: Wiki) -> LabelsDocument:
    """The labels in a file, once its schema and every quote in it are checked against the Wiki."""
    try:
        document = LabelsDocument.model_validate_json(path.read_bytes(), strict=True)
    except ValidationError as error:
        raise InvalidLabelsError(schema_problems(error, "labels file")) from error
    problems: list[str] = []
    seen: dict[tuple[str, str], int] = {}
    for index, label in enumerate(document.labels):
        problems += [f"labels[{index}]: {problem}" for problem in _problems(label, wiki)]
        first = seen.setdefault((label.article, label.claim), index)
        if first != index:
            problems.append(
                f"labels[{index}]: the same Claim of {label.article} is already in labels[{first}]"
            )
    if problems:
        raise InvalidLabelsError(tuple(problems))
    return document


def unverified_labels(document: LabelsDocument) -> list[int]:
    """The positions of the labels no human has verified."""
    return [index for index, label in enumerate(document.labels) if label.verified_by != HUMAN]


def _problems(label: LabeledClaim, wiki: Wiki) -> Iterator[str]:
    if label.verdict is not Verdict.NOT_FOUND and not label.evidence:
        yield f"a {label.verdict.value} label needs an evidence quote"
    article = next((each for each in wiki.articles if each.path == label.article), None)
    if article is None:
        yield f"{label.article} is not an Article of the Wiki"
    elif label.article_quote not in article.text:
        yield f"article_quote is not verbatim in {label.article}: {label.article_quote!r}"
    if article and not linked_raw_sources(article, wiki):
        yield f"{label.article} links to no Raw Source, so the Claim cannot be judged"
    for index, evidence in enumerate(label.evidence):
        yield from evidence_problems(evidence, f"evidence[{index}]", article, wiki)
