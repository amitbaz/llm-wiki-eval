"""Stand-ins for the providers bundle: a scripted LLM and a deterministic embedder.

The LLM answers the way a real provider would: an instance of the requested schema. Which request
it is answering is read off the schema's fields and the prompt, as a model would.
"""

import re
import zlib
from collections.abc import Sequence
from dataclasses import dataclass, field
from typing import Any

from pydantic import BaseModel

from llm_wiki_eval.core import LLM, BrokenAnswerError, LLMCall, NotJudgedReason, Providers

SUPPORTED, CONTRADICTED, NOT_FOUND = "yes", "no", "borderline"
"""The judge's answer for each Verdict, in the vocabulary of the DeepEval prompt it is sent."""
_COMPARED = {SUPPORTED: "supported", CONTRADICTED: "contradicted", NOT_FOUND: "not_found"}
"""The same answers in the vocabulary of the prompt for Comparative Claims."""


class InterruptedRunError(Exception):
    """Stands for whatever cuts a run short: a lost connection, a crash, Ctrl-C."""


def sentences_asked(prompt: str, *, first: bool) -> dict[int, str]:
    """The numbered sentences an extraction prompt asks about: the Article's, or the follow-up's
    own list."""
    section = "article" if first else "left_out"
    text = prompt.split(f"<{section}>\n")[1].split(f"\n</{section}>")[0]
    _, *parts = re.split(r"<s(\d+)>", text)
    return {
        int(number): sentence.split("\n\n")[0]
        for number, sentence in zip(parts[::2], parts[1::2], strict=True)
    }


@dataclass
class FakeLLM:
    claims: dict[str, list[tuple[str, str]]] = field(
        default_factory=dict[str, list[tuple[str, str]]]
    )
    """Text found only in one Article -> its (claim, article_quote) pairs."""
    comparative: tuple[str, ...] = ()
    """The claims extracted as Comparative Claims."""
    verdicts: dict[tuple[str, str], tuple[str, str]] = field(
        default_factory=dict[tuple[str, str], tuple[str, str]]
    )
    """(claim, text found only in one Raw Source) -> (answer, reason). Unscripted: SUPPORTED."""
    misquoted: dict[str, str] = field(default_factory=dict[str, str])
    """Claim -> text of the sentence it is given for, when its quote is in none."""
    skipped: tuple[str, ...] = ()
    """Texts of the sentences left out of the first answer about an Article."""
    ignored: tuple[str, ...] = ()
    """Texts of those left out of the follow-up's answer too."""
    claims_again: dict[str, list[tuple[str, str]]] = field(
        default_factory=dict[str, list[tuple[str, str]]]
    )
    """Like `claims`, for the follow-up. Unscripted: the same claims again."""
    queries: dict[str, str] = field(default_factory=dict[str, str])
    """Claim -> the search query given when asked to reformulate it. Unscripted: empty."""
    broken: dict[tuple[str, ...], NotJudgedReason] = field(
        default_factory=dict[tuple[str, ...], NotJudgedReason]
    )
    """Texts found together in one prompt only -> what is wrong with the answer to it."""
    name: str = "fake-llm"
    calls: int = 0
    prompts: list[str] = field(default_factory=list[str])
    """Every prompt asked, in order."""
    shared: list[str] = field(default_factory=list[str])
    """The start of each that was marked as shared with other calls."""
    fail_after: int | None = None
    """Answers this many calls, then raises `error`."""
    error: BaseException = field(default_factory=InterruptedRunError)

    @property
    def calls_made(self) -> tuple[LLMCall, ...]:
        """A token a word of each prompt, and ten for each answer. Like a provider, caches what is
        marked as shared the first time, and finds it there after that."""
        cached: set[str] = set()
        calls: list[LLMCall] = []
        for prompt, shared in zip(self.prompts, self.shared, strict=True):
            size = len(shared.split())
            written, read = (0, size) if shared in cached else (size, 0)
            calls.append(LLMCall(len(prompt.split()), 10, written, read))
            cached.add(shared)
        return tuple(calls)

    def generate[T: BaseModel](self, prompt: str, schema: type[T], *, shared: str = "") -> T:
        assert prompt.startswith(shared)
        if self.fail_after is not None and self.calls >= self.fail_after:
            raise self.error
        self.calls += 1
        self.prompts.append(prompt)
        self.shared.append(shared)
        for texts, reason in self.broken.items():
            if all(text in prompt for text in texts):
                raise BrokenAnswerError(reason)
        fields = schema.model_fields
        if "verdicts" in fields:
            return schema.model_validate({"verdicts": [self._verdict(prompt)]})
        if "verdict" in fields:
            answer = {"reason": "The Raw Sources show it.", **self._verdict(prompt)}
            return schema.model_validate({**answer, "verdict": _COMPARED[answer["verdict"]]})
        if "sentences" in fields:
            return schema.model_validate(self._extracted(prompt, first="table_claims" in fields))
        if "query" in fields:
            found = (query for claim, query in self.queries.items() if claim in prompt)
            return schema.model_validate({"query": next(found, "")})
        raise AssertionError(f"unexpected request for {schema.__name__}")

    def _extracted(self, prompt: str, *, first: bool) -> dict[str, Any]:
        """Each claim under the number of the sentence its quote is in, or as one of a table. A
        sentence without any has nothing to check."""
        sentences = sentences_asked(prompt, first=first)
        under: dict[int, list[dict[str, Any]]] = {number: [] for number in sentences}
        of_tables: list[dict[str, Any]] = []
        for claim in self._claims(prompt):
            quote = self.misquoted.get(claim["claim"], str(claim["article_quote"]))
            numbers = (each for each in sentences if quote in sentences[each])
            under.get(next(numbers, 0), of_tables).append(claim)
        left_out = (*self.ignored, *(self.skipped if first else ()))
        answered = [
            {"number": number, "nothing_to_check": not claims, "claims": claims}
            for number, claims in under.items()
            if not any(text in sentences[number] for text in left_out)
        ]
        return {"sentences": answered, "table_claims": of_tables}

    def _claims(self, prompt: str) -> list[dict[str, Any]]:
        again = self.claims_again if "<left_out>" in prompt else {}
        scripted = {**self.claims, **again}
        for marker, pairs in scripted.items():
            if marker in prompt:
                return [
                    {
                        "claim": claim,
                        "article_quote": quote,
                        "comparative": claim in self.comparative,
                    }
                    for claim, quote in pairs
                ]
        return []

    def _verdict(self, prompt: str) -> dict[str, Any]:
        for (claim, marker), (answer, reason) in self.verdicts.items():
            if claim in prompt and marker in prompt:
                return {"verdict": answer, "reason": reason}
        return {"verdict": SUPPORTED}


_DIMENSIONS = 512


@dataclass
class FakeEmbedder:
    """Texts are as similar as the words they share, where words of one meaning are the same."""

    meanings: dict[str, str] = field(default_factory=dict[str, str])
    """Word -> the word it means the same as."""
    name: str = "fake-embedder"
    embedded: list[str] = field(default_factory=list[str])
    """Every text embedded, in order."""

    def embed(self, texts: Sequence[str]) -> list[list[float]]:
        self.embedded.extend(texts)
        return [self._vector(text) for text in texts]

    def _vector(self, text: str) -> list[float]:
        vector = [0.0] * _DIMENSIONS
        for match in re.finditer(r"\w+", text.lower()):
            word = self.meanings.get(match[0], match[0])
            vector[zlib.crc32(word.encode()) % _DIMENSIONS] += 1
        return vector


@dataclass
class FakeBaseline:
    """Scores every answer 1.0 but those holding a text in `low`."""

    low: tuple[str, ...] = ()
    score: float | None = 1.0
    llm: LLM | None = None
    """Asked once per answer when given."""
    error: Exception | None = None
    """Raised instead of any score."""
    name: str = "Fake"
    version: str = "1"
    contexts: list[tuple[str, ...]] = field(default_factory=list[tuple[str, ...]])
    """The contexts of every answer, in order."""

    def faithfulness(self, question: str, answer: str, contexts: Sequence[str]) -> float | None:
        assert question
        if self.error:
            raise self.error
        self.contexts.append(tuple(contexts))
        if self.llm:
            self.llm.generate(answer, _Query)
        return 0.5 if any(text in answer for text in self.low) else self.score

    def expected_calls(self, answer_chars: int, context_chars: int) -> tuple[LLMCall, ...]:
        return (LLMCall(answer_chars + context_chars, 1),)


class _Query(BaseModel):
    query: str


def providers_with(llm: LLM, embedder: FakeEmbedder | None = None) -> Providers:
    return Providers(llm=llm, embedder=embedder or FakeEmbedder())
