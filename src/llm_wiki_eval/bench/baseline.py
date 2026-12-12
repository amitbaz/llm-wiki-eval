"""Runs an off-the-shelf faithfulness metric on the same copies as the evaluator, to compare."""

from collections.abc import Callable, Sequence
from dataclasses import dataclass
from functools import partial
from typing import Protocol

from llm_wiki_eval.bench.sentences import sentences
from llm_wiki_eval.checks import Checkpoints, Progress, articles_to_judge
from llm_wiki_eval.core import LLM, LLMCall
from llm_wiki_eval.retrieval import Retriever
from llm_wiki_eval.wiki import RawSource, Wiki


class Baseline(Protocol):
    """A metric that scores how far an answer follows from its contexts."""

    @property
    def name(self) -> str:
        """As shown to the user and recorded in `bench.json`."""
        ...

    @property
    def version(self) -> str:
        """A run does not resume from one with another version, whose prompts may differ."""
        ...

    def faithfulness(self, question: str, answer: str, contexts: Sequence[str]) -> float | None:
        """1.0 when the contexts support all of the answer; None when it has no score."""
        ...

    def expected_calls(self, answer_chars: int, context_chars: int) -> tuple[LLMCall, ...]:
        """The LLM calls scoring an answer is expected to take."""
        ...


@dataclass(frozen=True)
class FlaggedSentence:
    """A sentence the baseline scored below 1.0."""

    path: str
    """Its Article's, from the Wiki root."""
    span: tuple[int, int]
    """Start and end character in the Article."""


@dataclass(frozen=True)
class BaselineResult:
    sentences: int
    flagged: tuple[FlaggedSentence, ...]
    calls: tuple[LLMCall, ...]
    """The LLM calls behind it, including those made before an interruption."""


def run_baseline(
    baseline: Baseline,
    llm: LLM,
    wiki: Wiki,
    retriever: Retriever,
    progress: Progress,
    checkpoints: Checkpoints,
) -> BaselineResult:
    """Scores every sentence of the judged Articles that a fault can be in, each as one answer.

    Such a metric gives one score for an answer and does not say where the problem is, so only an
    answer of one sentence can be matched to a Planted Fault. Its contexts are the passages the
    evaluator would retrieve for a Claim of the same words. `baseline` must ask `llm`. Each score is
    saved in `checkpoints`, which must be for this Wiki and retriever only.
    """

    def score(question: str, text: str, linked: tuple[str, ...]) -> float | None:
        contexts = [passage.text for passage in retriever.retrieve(text, linked)]
        return baseline.faithfulness(question, text, contexts)

    count = 0
    flagged: list[FlaggedSentence] = []
    calls: list[LLMCall] = []
    to_judge = articles_to_judge(wiki)
    for number, (article, linked) in enumerate(to_judge, start=1):
        progress.article_started(article.path, number, len(to_judge))
        question = f"What does the article {article.path} say?"
        for sentence in sentences(article):
            count += 1
            text = article.text[sentence.start : sentence.end]
            step = checkpoints.step(
                llm, f"{article.path}@{sentence.start}", partial(score, question, text, linked)
            )
            calls.extend(step.calls)
            if step.result is not None and step.result < 1:
                flagged.append(FlaggedSentence(article.path, (sentence.start, sentence.end)))
    return BaselineResult(sentences=count, flagged=tuple(flagged), calls=tuple(calls))


def expected_baseline_calls(
    baseline: Baseline, wiki: Wiki, passage_chars: Callable[[RawSource], int]
) -> tuple[LLMCall, ...]:
    """`passage_chars` gives the most characters of a Raw Source a sentence is scored against."""
    sizes = {raw.path: passage_chars(raw) for raw in wiki.raw_sources}
    return tuple(
        call
        for article, linked in articles_to_judge(wiki)
        for sentence in sentences(article)
        for call in baseline.expected_calls(
            sentence.end - sentence.start, sum(sizes[path] for path in linked)
        )
    )
