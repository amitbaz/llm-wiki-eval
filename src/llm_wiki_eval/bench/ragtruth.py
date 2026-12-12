"""Reads a selection of RAGTruth sentences: what LLMs wrote from a source text, with the mistakes
people marked in it (https://github.com/ParticleMedia/RAGTruth).

A reader of its own, because the correct sentences have no evidence quote and so do not fit a labels
file. The source texts are not ours to publish: the file that holds them is built from a download,
and the results only name them.
"""

from collections.abc import Iterator
from pathlib import Path
from typing import Annotated, Literal

from pydantic import Field, ValidationError

from llm_wiki_eval.bench.entries import (
    EntriesModel,
    InvalidEntriesError,
    NonBlank,
    schema_problems,
)
from llm_wiki_eval.bench.judge_score import JudgeCase
from llm_wiki_eval.core import Claim, Location, Verdict

_VERDICTS = {
    "Evident Conflict": Verdict.CONTRADICTED,
    "Subtle Conflict": Verdict.CONTRADICTED,
    "Evident Baseless Info": Verdict.NOT_FOUND,
    "Subtle Baseless Info": Verdict.NOT_FOUND,
}


class InvalidSelectionError(InvalidEntriesError):
    """A selection file that cannot be used, with everything found wrong in it."""


class Mark(EntriesModel):
    """A mistake the annotators marked."""

    label_type: Literal[
        "Evident Conflict", "Subtle Conflict", "Evident Baseless Info", "Subtle Baseless Info"
    ]
    text: NonBlank
    """The marked part of the sentence."""
    note: str
    """The annotator's comment; may be empty, and may quote the source text."""
    implicit_true: bool
    """True in the world, by the annotators, though the source text does not say it."""


class SourceText(EntriesModel):
    task: Literal["Summary", "QA"]
    question: str | None
    """What the LLM was asked to answer from the text, if it was not asked to summarize it."""
    text: NonBlank


class SelectedSentence(EntriesModel):
    response: NonBlank
    """RAGTruth's ID of the LLM's response that holds the sentence."""
    start: int
    """First character of the sentence in the response."""
    model: NonBlank
    """The LLM that wrote the response."""
    source: str
    """RAGTruth's ID of the source text."""
    marks: tuple[Mark, ...]
    """Empty for a sentence in which nothing was marked."""
    sentence: NonBlank
    """As the LLM wrote it."""
    claim: NonBlank
    """What is judged: the sentence, reworded if it cannot stand alone."""
    rewording: NonBlank | None
    """Why the sentence was reworded; None when it was not."""

    @property
    def expected(self) -> Verdict:
        return _VERDICTS[self.marks[0].label_type] if self.marks else Verdict.SUPPORTED


class RagtruthSelection(EntriesModel):
    """The contents of a selection file. Bump `schema_version` on breaking changes."""

    schema_version: Literal[1]
    dataset: NonBlank
    commit: NonBlank
    """The commit of the dataset it was taken from."""
    licence: NonBlank
    sources: dict[str, SourceText]
    """By RAGTruth's ID."""
    sentences: Annotated[tuple[SelectedSentence, ...], Field(min_length=1)]


def read_selection(path: Path) -> RagtruthSelection:
    try:
        selection = RagtruthSelection.model_validate_json(path.read_bytes(), strict=True)
    except ValidationError as error:
        raise InvalidSelectionError(schema_problems(error, "selection file")) from error
    problems: list[str] = []
    seen: dict[tuple[str, int], int] = {}
    for index, each in enumerate(selection.sentences):
        problems += [f"sentences[{index}]: {problem}" for problem in _problems(each, selection)]
        first = seen.setdefault((each.response, each.start), index)
        if first != index:
            problems.append(
                f"sentences[{index}]: the same sentence is already in sentences[{first}]"
            )
    if problems:
        raise InvalidSelectionError(tuple(problems))
    return selection


def ragtruth_cases(selection: RagtruthSelection) -> tuple[JudgeCase, ...]:
    return tuple(
        JudgeCase(
            claim=Claim(
                text=each.claim,
                article_quote=each.sentence,
                location=Location(path=f"RAGTruth response {each.response} ({each.model})"),
                comparative=False,
            ),
            article_passage=each.sentence,
            raw_texts={f"RAGTruth source {each.source}": selection.sources[each.source].text},
            expected=each.expected,
            texts_publishable=False,
            reason=" ".join(map(_reason, each.marks)) or "Nothing was marked in this sentence.",
        )
        for each in selection.sentences
    )


def _reason(mark: Mark) -> str:
    """Without the annotator's note, which often quotes the source text."""
    found_true = " The annotators found it true in the world." if mark.implicit_true else ""
    return f'Marked as {mark.label_type}: "{mark.text}".{found_true}'


def _problems(sentence: SelectedSentence, selection: RagtruthSelection) -> Iterator[str]:
    if sentence.source not in selection.sources:
        yield f"no source {sentence.source} in sources"
    for index, mark in enumerate(sentence.marks):
        if mark.text not in sentence.sentence:
            yield f"marks[{index}].text is not in the sentence: {mark.text!r}"
    if len({_VERDICTS[mark.label_type] for mark in sentence.marks}) > 1:
        yield "marked as both conflicting and baseless, so no one Verdict is right"
    if sentence.claim != sentence.sentence and sentence.rewording is None:
        yield "the claim differs from the sentence, but no reason for the rewording is given"
