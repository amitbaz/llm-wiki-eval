"""Saves the steps of a run as LangGraph checkpoints, so an interrupted run resumes after them."""

import hashlib
import json
import sqlite3
import time
from collections.abc import Callable, Generator
from contextlib import closing, contextmanager
from dataclasses import dataclass
from importlib.metadata import version
from pathlib import Path
from typing import Any

from langgraph.checkpoint.serde.jsonplus import JsonPlusSerializer
from langgraph.checkpoint.sqlite import SqliteSaver

from llm_wiki_eval.checks.estimate import ArticleSelection, articles_to_judge
from llm_wiki_eval.core import (
    LLM,
    BlendedContradiction,
    BrokenAnswerError,
    Claim,
    JointVerdict,
    LLMCall,
    MisattributedClaim,
    NotJudgedReason,
    Providers,
    RetrievalMode,
    SourceVerdict,
    UnsupportedClaim,
    Verdict,
)
from llm_wiki_eval.wiki import Wiki

CHECKPOINT_VERSION = 4
"""Bump when the flow's steps, its prompts or the state they save change, so older checkpoints are
not read."""


@dataclass(frozen=True)
class Took:
    """What the steps of the flow that call the LLM took."""

    calls: tuple[LLMCall, ...] = ()
    seconds: float = 0.0

    def __add__(self, other: "Took") -> "Took":
        # Either may come from a checkpoint, which gives tuples back as lists.
        return Took((*self.calls, *other.calls), self.seconds + other.seconds)


_SAVED_TYPES = (
    BlendedContradiction,
    Claim,
    JointVerdict,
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
    """What a step of the flow changes in its state: its results, or `not_judged` with the reason
    when an LLM answer was broken, so that a resumed run does not ask again; and `took`, the LLM
    calls it made and how long it ran."""
    calls_before = len(llm.calls_made)
    started = time.monotonic()
    try:
        changes = step()
    except BrokenAnswerError as error:
        changes = {"not_judged": error.reason}
    took = Took(llm.calls_made[calls_before:], time.monotonic() - started)
    return {**changes, "took": took}


def run_key(
    wiki: Wiki, selection: ArticleSelection, providers: Providers, retrieval: RetrievalMode
) -> str:
    """The same for two runs only if they would judge the same text in the same way.

    Every Raw Source counts, linked or not, because keyword ranking depends on all of them.
    """
    run = [
        CHECKPOINT_VERSION,
        version("llm-wiki-eval"),
        str(wiki.root.resolve()),
        providers.llm.name,
        providers.extractor.name,
        providers.embedder.name,
        retrieval.value,
        [(article.path, article.text) for article, _ in articles_to_judge(wiki, selection)],
        [(raw.path, raw.text) for raw in wiki.raw_sources],
    ]
    return hashlib.sha256(json.dumps(run).encode()).hexdigest()[:16]


class Checkpoints:
    """Runs LangGraph graphs so that a step finished once, in this run or before it was
    interrupted, is not run again."""

    def __init__(self, saver: SqliteSaver) -> None:
        self.saver = saver
        """The checkpointer to compile the graphs with."""
        self.earlier_seconds = 0.0
        """What the steps finished before the interruption took, of the graphs run so far."""

    def run(self, graph: Any, state: object, thread: str) -> Any:
        """The graph's final state. `thread` names this piece of work within the run."""
        config = {"configurable": {"thread_id": thread}}
        saved = graph.get_state(config)
        if took := saved.values.get("took"):
            self.earlier_seconds += took.seconds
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
    with closing(connection):
        serde = JsonPlusSerializer(allowed_msgpack_modules=_SAVED_TYPES)
        yield Checkpoints(SqliteSaver(connection, serde=serde))
