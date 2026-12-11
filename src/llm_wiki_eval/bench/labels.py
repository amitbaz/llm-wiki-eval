"""Labeled Claims: Verdicts an agent proposed and a human verified, with verbatim evidence."""

from collections import Counter
from collections.abc import Iterator
from pathlib import Path
from typing import Annotated, Literal

from pydantic import ConfigDict, Field, StringConstraints, ValidationError

from llm_wiki_eval.core import FrozenModel, Verdict
from llm_wiki_eval.wiki import Wiki

HUMAN = "human"
"""The only `verified_by` the Benchmark accepts."""

_NonBlank = Annotated[str, StringConstraints(pattern=r"\S")]


class InvalidLabelsError(Exception):
    """A labels file that cannot be trusted, with everything found wrong in it."""

    def __init__(self, problems: tuple[str, ...]) -> None:
        super().__init__("\n".join(problems))
        self.problems = problems


class _LabelsModel(FrozenModel):
    model_config = ConfigDict(extra="forbid")


class ProposedBy(_LabelsModel):
    model: _NonBlank
    """The provider's exact model ID."""
    effort: _NonBlank | None = None
    """The agent's reasoning effort setting, if it has one."""
    agent: _NonBlank
    """The harness the model ran in, such as `claude-code` or `codex`."""


class Evidence(_LabelsModel):
    raw_source: str
    """Relative to the Wiki root."""
    quote: _NonBlank


class LabeledClaim(_LabelsModel):
    claim: _NonBlank
    article: str
    """Relative to the Wiki root."""
    article_quote: _NonBlank
    comparative: bool
    """Whether this is a Comparative Claim."""
    verdict: Verdict
    """Over all the Article's linked Raw Sources: Supported when any supports the Claim, or for a
    Comparative Claim when they support it together."""
    reason: _NonBlank
    evidence: tuple[Evidence, ...]
    """May be empty only for Not Found: there is no passage to quote."""
    proposed_by: ProposedBy
    verified_by: str | None
    """`human` once a human has checked the label; None until then."""


class LabelsDocument(_LabelsModel):
    """The contents of a labels file. Bump `schema_version` on breaking changes."""

    schema_version: Literal[1]
    labels: Annotated[tuple[LabeledClaim, ...], Field(min_length=1)]


class LabelsSummary(FrozenModel):
    """The human-verified labels a Benchmark run was given."""

    claims: int
    verdicts: dict[Verdict, int]


def read_labels(path: Path, wiki: Wiki) -> LabelsDocument:
    """The labels in a file, once its schema and every quote in it are checked against the Wiki."""
    try:
        document = LabelsDocument.model_validate_json(path.read_bytes(), strict=True)
    except ValidationError as error:
        raise InvalidLabelsError(
            tuple(f"{_location(each['loc'])}: {each['msg']}" for each in error.errors())
        ) from error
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


def summarize_labels(document: LabelsDocument) -> LabelsSummary:
    counts = Counter(label.verdict for label in document.labels)
    return LabelsSummary(
        claims=len(document.labels),
        verdicts={verdict: counts[verdict] for verdict in Verdict if counts[verdict]},
    )


def _location(parts: tuple[int | str, ...]) -> str:
    """Where in the file a schema problem is, such as `labels[3].proposed_by.model`."""
    path = "".join(f"[{part}]" if isinstance(part, int) else f".{part}" for part in parts)
    return path.lstrip(".") or "labels file"


def _problems(label: LabeledClaim, wiki: Wiki) -> Iterator[str]:
    if label.verdict is not Verdict.NOT_FOUND and not label.evidence:
        yield f"a {label.verdict.value} label needs an evidence quote"
    article = next((each for each in wiki.articles if each.path == label.article), None)
    if article is None:
        yield f"{label.article} is not an Article of the Wiki"
    elif label.article_quote not in article.text:
        yield f"article_quote is not verbatim in {label.article}: {label.article_quote!r}"
    for index, evidence in enumerate(label.evidence):
        raw = next((each for each in wiki.raw_sources if each.path == evidence.raw_source), None)
        if raw is None:
            yield f"{evidence.raw_source} is not a Raw Source of the Wiki"
            continue
        if evidence.quote not in raw.text:
            yield (
                f"evidence[{index}].quote is not verbatim in {evidence.raw_source}: "
                f"{evidence.quote!r}"
            )
        if article and all(link.resolved != raw.resolved for link in article.raw_links):
            yield f"{label.article} has no Raw Link to {evidence.raw_source}"
