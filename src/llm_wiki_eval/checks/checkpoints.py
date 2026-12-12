"""Saves the steps of a run as LangGraph checkpoints, so an interrupted run resumes after them."""

import hashlib
import json
import sqlite3
import time
from collections.abc import Callable, Generator
from contextlib import contextmanager
from dataclasses import dataclass
from importlib.metadata import version
from pathlib import Path
from typing import Any, NotRequired, TypedDict

from langgraph.checkpoint.serde.jsonplus import JsonPlusSerializer
from langgraph.checkpoint.sqlite import SqliteSaver
from langgraph.graph import END, START, StateGraph  # pyright: ignore[reportMissingTypeStubs]

from llm_wiki_eval.checks.claims import Extracted, claim_prompts
from llm_wiki_eval.checks.estimate import ArticleSelection, articles_to_judge
from llm_wiki_eval.core import (
    LLM,
    BlendedContradiction,
    BrokenAnswerError,
    Claim,
    JointVerdict,
    JudgedClaim,
    LLMCall,
    MisattributedClaim,
    NotJudgedReason,
    Providers,
    RetrievalMode,
    SourceVerdict,
    UnsupportedClaim,
    Verdict,
)
from llm_wiki_eval.judge import judge_prompts
from llm_wiki_eval.wiki import Wiki

CHECKPOINT_VERSION = 7
"""Bump when the flow's steps or the state they save change, so older checkpoints are not read."""


@dataclass(frozen=True)
class Took:
    """What the steps of the flow that call the LLM took."""

    calls: tuple[LLMCall, ...] = ()
    spans: tuple[tuple[float, float], ...] = ()
    """When each step started and ended, by the clock, since steps can run at the same time."""

    def __add__(self, other: "Took") -> "Took":
        # Either may come from a checkpoint, which gives tuples back as lists.
        return Took((*self.calls, *other.calls), (*self.spans, *other.spans))


_SAVED_TYPES = (
    BlendedContradiction,
    Claim,
    Extracted,
    JointVerdict,
    JudgedClaim,
    LLMCall,
    MisattributedClaim,
    NotJudgedReason,
    SourceVerdict,
    Took,
    UnsupportedClaim,
    Verdict,
)
"""The only classes rebuilt from a checkpoint file; LangGraph otherwise rebuilds any it names."""


def measured(llm: LLM, step: Callable[[], dict[str, object]]) -> dict[str, object]:
    """What a step of the flow, done by one thread, changes in its state: its results, or
    `not_judged` with the reason when an LLM answer was broken, so that a resumed run does not ask
    again; and `took`, the LLM calls it made and when it ran."""
    calls_before = len(llm.calls_made)
    started = time.time()
    try:
        changes = step()
    except BrokenAnswerError as error:
        changes = {"not_judged": error.reason}
    took = Took(llm.calls_made[calls_before:], ((started, time.time()),))
    return {**changes, "took": took}


def run_key(providers: Providers, *work: object) -> str:
    """The same for two runs only if they would ask the same models the same questions.

    `work` is everything that decides what is asked and reported, besides the models and prompts.
    """
    run = [
        CHECKPOINT_VERSION,
        version("llm-wiki-eval"),
        providers.llm.name,
        providers.extractor.name,
        providers.embedder.name,
        claim_prompts(),
        judge_prompts(),
        work,
    ]
    # Models and dataclasses show all their fields in their repr.
    return hashlib.sha256(json.dumps(run, default=repr).encode()).hexdigest()[:16]


def evaluation_key(
    wiki: Wiki, selection: ArticleSelection, providers: Providers, retrieval: RetrievalMode
) -> str:
    """The same for two runs only if they would judge the same text in the same way.

    Every Raw Source counts, linked or not, because keyword ranking depends on all of them.
    """
    return run_key(
        providers,
        "eval",
        str(wiki.root.resolve()),
        retrieval.value,
        [(article.path, article.text) for article, _ in articles_to_judge(wiki, selection)],
        [(raw.path, raw.text) for raw in wiki.raw_sources],
    )


class _StepState(TypedDict):
    thread: str
    result: NotRequired[Any]
    not_judged: NotRequired[NotJudgedReason]
    took: NotRequired[Took]


@dataclass(frozen=True)
class Step[T]:
    """What a piece of work that is not a flow of its own gave."""

    result: T | None
    not_judged: NotJudgedReason | None
    """Set instead of `result` when an LLM answer was broken."""
    calls: tuple[LLMCall, ...]


class Checkpoints:
    """Runs LangGraph graphs so that a step finished once, in this run or before it was
    interrupted, is not run again. Several threads may do so at once, each with other threads of
    the graphs: LangGraph's checkpointer takes a lock."""

    def __init__(self, saver: SqliteSaver, part: str = "") -> None:
        self.saver = saver
        """The checkpointer to compile the graphs with."""
        self._part = part
        self._earlier: list[tuple[float, float]] = []
        """When each step finished before the interruption ran."""

    @property
    def earlier_seconds(self) -> float:
        """What the steps finished before the interruption took, of the graphs run so far. Time in
        which several ran counts once."""
        total, end = 0.0, 0.0
        for started, ended in sorted(self._earlier):
            total += max(0.0, ended - max(started, end))
            end = max(end, ended)
        return total

    def part(self, name: str) -> "Checkpoints":
        """For a part of the run that names its threads as other parts do, with its own
        `earlier_seconds`. No other part may have the same name."""
        return Checkpoints(self.saver, f"{self._part}{name}|")

    def step[T](self, llm: LLM, thread: str, work: Callable[[], T]) -> Step[T]:
        """Does `work`, which asks `llm` only, as a graph of one step. Its result must be of a type
        that is rebuilt from a checkpoint; see `_SAVED_TYPES`."""

        def work_node(state: _StepState) -> dict[str, object]:
            return measured(llm, lambda: {"result": work()})

        graph = StateGraph(_StepState)
        graph.add_node("work", work_node)  # pyright: ignore[reportUnknownMemberType]
        graph.add_edge(START, "work")
        graph.add_edge("work", END)
        compiled = graph.compile(checkpointer=self.saver)  # pyright: ignore[reportUnknownMemberType]
        state: _StepState = self.run(compiled, {"thread": thread}, thread)
        took = state.get("took")
        return Step(
            result=state.get("result"),
            not_judged=state.get("not_judged"),
            calls=tuple(took.calls) if took else (),
        )

    def run(self, graph: Any, state: object, thread: str) -> Any:
        """The graph's final state. `thread` names this piece of work within its part."""
        config = {"configurable": {"thread_id": self._part + thread}}
        saved = graph.get_state(config)
        if took := saved.values.get("took"):
            self._earlier.extend((started, ended) for started, ended in took.spans)
        started = saved.created_at is not None
        # `next` alone is also empty when the last step's results are saved but not yet the
        # checkpoint after it; the step is then still among the tasks, and the graph goes on.
        if started and not saved.next and not saved.tasks:
            return saved.values
        # Without a new input, LangGraph goes on from the last saved step. "sync" saves each step
        # before the next starts, so even a killed process loses only the step it was in.
        return graph.invoke(None if started else state, config, durability="sync")


@contextmanager
def open_checkpoints(path: Path | None) -> Generator[Checkpoints]:
    """The checkpoints in the file at `path`, created if new; kept in memory only when None."""
    # LangGraph saves from its own threads, under a lock.
    connection = sqlite3.connect(path or ":memory:", check_same_thread=False)
    serde = JsonPlusSerializer(allowed_msgpack_modules=_SAVED_TYPES)
    saver = SqliteSaver(connection, serde=serde)
    try:
        yield Checkpoints(saver)
    finally:
        # A thread the run no longer waits for may be saving; see `Workers`.
        with saver.lock:
            connection.close()
