"""What the files an agent writes and a human verifies have in common: who proposed an entry, its
verbatim quotes, and the problems that make a file unusable."""

from collections.abc import Iterator
from typing import Annotated

from pydantic import ConfigDict, StringConstraints, ValidationError

from llm_wiki_eval.core import FrozenModel
from llm_wiki_eval.wiki import Article, Wiki

HUMAN = "human"
"""The only `verified_by` the Benchmark accepts."""

NonBlank = Annotated[str, StringConstraints(pattern=r"\S")]


class InvalidEntriesError(Exception):
    """A file that cannot be trusted, with everything found wrong in it."""

    def __init__(self, problems: tuple[str, ...]) -> None:
        super().__init__("\n".join(problems))
        self.problems = problems


class EntriesModel(FrozenModel):
    model_config = ConfigDict(extra="forbid")


class ProposedBy(EntriesModel):
    model: NonBlank
    """The provider's exact model ID."""
    effort: NonBlank | None = None
    """The agent's reasoning effort setting, if it has one."""
    agent: NonBlank
    """The harness the model ran in, such as `claude-code` or `codex`."""


class Evidence(EntriesModel):
    raw_source: str
    """Relative to the Wiki root."""
    quote: NonBlank


def schema_problems(error: ValidationError, file: str) -> tuple[str, ...]:
    """Each with where in the file it is, such as `labels[3].proposed_by.model`; `file` names the
    file itself."""

    def location(parts: tuple[int | str, ...]) -> str:
        path = "".join(f"[{part}]" if isinstance(part, int) else f".{part}" for part in parts)
        return path.lstrip(".") or file

    return tuple(f"{location(each['loc'])}: {each['msg']}" for each in error.errors())


def evidence_problems(
    evidence: Evidence, field: str, article: Article | None, wiki: Wiki
) -> Iterator[str]:
    """`article` is the one the entry is about; None when the Wiki has no such Article."""
    raw = next((each for each in wiki.raw_sources if each.path == evidence.raw_source), None)
    if raw is None:
        yield f"{evidence.raw_source} is not a Raw Source of the Wiki"
        return
    if evidence.quote not in raw.text:
        yield f"{field}.quote is not verbatim in {evidence.raw_source}: {evidence.quote!r}"
    if article and all(link.resolved != raw.resolved for link in article.raw_links):
        yield f"{article.path} has no Raw Link to {evidence.raw_source}"
