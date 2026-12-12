"""Runs an off-the-shelf faithfulness metric on the same copies as the evaluator, to compare."""

from collections import Counter
from collections.abc import Callable, Sequence
from dataclasses import dataclass
from functools import partial
from threading import Lock
from typing import Protocol

from llm_wiki_eval.checks import Checkpoints, Progress, Step, Workers, articles_to_judge
from llm_wiki_eval.core import LLM, LLMCall
from llm_wiki_eval.retrieval import Retriever
from llm_wiki_eval.wiki import Article, RawSource, Wiki
from llm_wiki_eval.wiki.sentences import Sentence, sentences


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
    """Those with a score."""
    not_scored: int
    """Those left without one, by a broken LLM answer or by the metric itself."""
    flagged: tuple[FlaggedSentence, ...]
    calls: tuple[LLMCall, ...]
    """The LLM calls behind it, including those made before an interruption."""


class _Reporting:
    """Tells `progress` of each Article when the first of its sentences is started, and when all
    are done."""

    def __init__(self, progress: Progress, paths: Sequence[str]) -> None:
        """`paths` gives the Article of each sentence."""
        self._progress = progress
        self._numbers = {path: number for number, path in enumerate(dict.fromkeys(paths), start=1)}
        self._left = Counter(paths)
        self._started: set[str] = set()
        self._counting = Lock()

    def started(self, path: str) -> None:
        with self._counting:
            first = path not in self._started
            self._started.add(path)
        if first:
            self._progress.article_started(path, self._numbers[path], len(self._numbers))

    def done(self, path: str) -> None:
        with self._counting:
            self._left[path] -= 1
            last = not self._left[path]
        if last:
            self._progress.article_done(path)


def run_baseline(
    baseline: Baseline,
    llm: LLM,
    wiki: Wiki,
    retriever: Retriever,
    progress: Progress,
    checkpoints: Checkpoints,
    concurrency: int = 1,
) -> BaselineResult:
    """Scores every sentence of the judged Articles that a fault can be in, each as one answer.

    Such a metric gives one score for an answer and does not say where the problem is, so only an
    answer of one sentence can be matched to a Planted Fault. Its contexts are the passages the
    evaluator would retrieve for a Claim of the same words. `baseline` must ask `llm`. Each score is
    saved in `checkpoints`, which must be for this Wiki and retriever only. At most `concurrency`
    answers are scored at once, each with one LLM call after another, so `baseline` must bear being
    asked by several threads.
    """

    def score(question: str, text: str, linked: tuple[str, ...]) -> float | None:
        contexts = [passage.text for passage in retriever.retrieve(text, linked)]
        return baseline.faithfulness(question, text, contexts)

    flagged: list[FlaggedSentence] = []
    not_scored = 0
    calls: list[LLMCall] = []
    todo = [
        (article, linked, sentence)
        for article, linked in articles_to_judge(wiki)
        for sentence in sentences(article)
    ]
    reporting = _Reporting(progress, [article.path for article, _, _ in todo])

    def step(work: tuple[Article, tuple[str, ...], Sentence]) -> Step[float | None]:
        article, linked, sentence = work
        reporting.started(article.path)
        question = f"What does the article {article.path} say?"
        text = article.text[sentence.start : sentence.end]
        done = checkpoints.step(
            llm, f"{article.path}@{sentence.start}", partial(score, question, text, linked)
        )
        reporting.done(article.path)
        return done

    with Workers(concurrency, progress.stopping, threads=concurrency) as workers:
        for (article, _, sentence), done in zip(todo, workers.map(step, todo), strict=True):
            calls.extend(done.calls)
            if done.result is None:
                not_scored += 1
            elif done.result < 1:
                flagged.append(FlaggedSentence(article.path, (sentence.start, sentence.end)))
    return BaselineResult(
        sentences=len(todo) - not_scored,
        not_scored=not_scored,
        flagged=tuple(flagged),
        calls=tuple(calls),
    )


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
