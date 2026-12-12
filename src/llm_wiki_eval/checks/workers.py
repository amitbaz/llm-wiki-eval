"""Runs the work of a run on several threads, with a limit on the LLM calls made at once.

What the threads share is safe to share: LangGraph's SQLite checkpointer takes a lock for every
access and a compiled graph keeps no state of its own, the retrieval caches open a connection per
query, DeepEval gets a new metric per Verdict, and each LLM tells the calls of one thread from those
of another.
"""

import time
from collections.abc import Callable, Generator, Iterable, Iterator
from concurrent.futures import FIRST_COMPLETED, Future, wait
from contextlib import AbstractContextManager, contextmanager
from functools import partial
from queue import SimpleQueue
from threading import Condition, Thread, local
from types import TracebackType
from typing import Any, Self

from pydantic import BaseModel

from llm_wiki_eval.core import LLM, BrokenAnswerError, LLMCall

_THREADS_PER_CALL = 4
"""More threads than calls at once, so that those waiting for another call to cache the text they
share leave none of the calls unused."""
_CACHED_SECONDS = 240
"""How long a text is taken to stay in the provider's prompt cache after a call that used it. It is
kept for 5 minutes, counted from the start of the call."""
_QUICK_SECONDS = 1
_GRACE_SECONDS = 15
"""How long a run that has to stop waits for the calls in progress, so that their answers are
saved. Those that take longer are asked again when the run is resumed."""


class StoppedError(Exception):
    """Raised in place of an LLM call once the run has to stop."""


class Workers:
    """Does work on threads of its own, or at once in the caller's when `concurrency` is 1.

    The first error of any piece of work stops the others: no LLM call is made after it, and
    `result` raises it. Leaving the context with an error does the same, and waits a little for the
    calls in progress.
    """

    def __init__(
        self,
        concurrency: int,
        stopping: Callable[[], None] = lambda: None,
        threads: int | None = None,
    ) -> None:
        """At most `concurrency` calls are made at once to the LLMs given by `limited`. `stopping`
        is told when a run that has to stop waits for calls in progress.
        Work that asks an LLM in another way is limited by giving the number of `threads`."""
        self._concurrency = concurrency
        self._most_threads = threads or concurrency * _THREADS_PER_CALL
        self._stopping = stopping
        self._threads: list[Thread] = []
        self._started = 0
        self._work_of = local()
        """`number` is the place in the order of starting of the work a thread does."""
        self._queue: SimpleQueue[Callable[[], None] | None] = SimpleQueue()
        self._failed: Future[None] = Future()
        """Done, with the first error, once a piece of work raised one."""
        self._changed = Condition()
        """Guards what follows."""
        self._stopped = False
        self._running = 0
        self._waiting: dict[int, str] = {}
        """Number of a piece of work -> the shared text of the call it waits to make."""
        self._caching: set[str] = set()
        """Texts that a call in progress puts in the prompt cache."""
        self._cached: dict[str, float] = {}
        """Text -> when the last call that used it started."""

    def __enter__(self) -> Self:
        return self

    def __exit__(
        self,
        kind: type[BaseException] | None,
        error: BaseException | None,
        trace: TracebackType | None,
    ) -> None:
        if error:
            self._stop()
        for _ in self._threads:
            self._queue.put(None)
        if error is None:
            self._end_within(None)
        elif not self._end_within(_QUICK_SECONDS):
            self._stopping()
            self._end_within(_GRACE_SECONDS)

    def _end_within(self, seconds: float | None) -> bool:
        deadline = None if seconds is None else time.monotonic() + seconds
        for thread in self._threads:
            thread.join(None if deadline is None else max(0, deadline - time.monotonic()))
        return not any(thread.is_alive() for thread in self._threads)

    def start[T](self, work: Callable[[], T]) -> "Future[T]":
        """Does `work` as soon as a thread is free, in the order given."""
        future: Future[T] = Future()
        if self._concurrency == 1:
            future.set_result(work())
            return future
        self._started += 1
        self._queue.put(partial(self._do, self._started, work, future))
        if len(self._threads) < self._most_threads:
            # Daemons, so that a call that never ends cannot keep the program from ending.
            thread = Thread(target=self._work, daemon=True)
            self._threads.append(thread)
            thread.start()
        return future

    def result[T](self, started: "Future[T]") -> T:
        """What a piece of work gave, once it is done. Raises the first error of any."""
        # On Windows, Ctrl-C only gets through between waits.
        either: list[Future[Any]] = [started, self._failed]
        while not wait(either, timeout=1, return_when=FIRST_COMPLETED).done:
            pass
        if self._failed.done():
            self._failed.result()
        return started.result()

    def map[A, T](self, work: Callable[[A], T], each: Iterable[A]) -> Iterator[T]:
        """What `work` gives for each, in order. With a `concurrency` of 1, the next is only worked
        on when asked for."""
        if self._concurrency == 1:
            return map(work, each)
        return map(self.result, [self.start(partial(work, one)) for one in each])

    def _work(self) -> None:
        while task := self._queue.get():
            task()

    def _do[T](self, number: int, work: Callable[[], T], future: "Future[T]") -> None:
        if self._stopped:
            return
        self._work_of.number = number
        try:
            future.set_result(work())
        except StoppedError:
            pass
        except BaseException as error:
            with self._changed:
                if not self._failed.done():
                    self._failed.set_exception(error)
            self._stop()

    def _stop(self) -> None:
        with self._changed:
            self._stopped = True
            self._changed.notify_all()

    def limited(self, llm: LLM) -> LLM:
        """The same LLM, its calls counted against the limit."""
        return llm if self._concurrency == 1 else _LimitedLLM(llm, self._turn)

    @contextmanager
    def _turn(self, shared: str) -> Generator[None]:
        """Waits until one more call may start. The work that was started first goes first, so that
        little is left half-done when the run is stopped.

        The first call with a `shared` text goes alone, as others can only read the text from the
        provider's cache once its answer has begun. We know that when it has ended.
        """

        number: int = self._work_of.number

        def free() -> bool:
            if self._stopped:
                return True
            able = (each for each, text in self._waiting.items() if text not in self._caching)
            return self._running < self._concurrency and min(able, default=None) == number

        with self._changed:
            self._waiting[number] = shared
            self._changed.wait_for(free)
            del self._waiting[number]
            if self._stopped:
                raise StoppedError
            self._running += 1
            started = time.monotonic()
            last = self._cached.get(shared)
            first = bool(shared) and (last is None or started - last > _CACHED_SECONDS)
            if first:
                self._caching.add(shared)
            elif shared:
                self._cached[shared] = started
            # The next in line may be able to start too.
            self._changed.notify_all()
        answered = False
        try:
            yield
            answered = True
        except BrokenAnswerError:
            answered = True
            raise
        finally:
            with self._changed:
                self._running -= 1
                if first:
                    self._caching.discard(shared)
                    if answered:
                        self._cached[shared] = started
                self._changed.notify_all()


class _LimitedLLM:
    def __init__(self, llm: LLM, turn: Callable[[str], AbstractContextManager[None]]) -> None:
        self._llm = llm
        self._turn = turn

    @property
    def name(self) -> str:
        return self._llm.name

    @property
    def calls_made(self) -> tuple[LLMCall, ...]:
        return self._llm.calls_made

    def generate[T: BaseModel](self, prompt: str, schema: type[T], *, shared: str = "") -> T:
        with self._turn(shared):
            return self._llm.generate(prompt, schema, shared=shared)
