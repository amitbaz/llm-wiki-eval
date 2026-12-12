"""Contract test of the Ragas baseline: the real, pinned Ragas with a stub LLM, offline.

Skipped without the `baselines` extra, so run it when upgrading Ragas.
"""

import importlib
import json
from dataclasses import dataclass, field
from pathlib import Path

import pytest
from conftest import MakeWiki
from fakes import providers_with
from pydantic import BaseModel
from test_bench import FILES, SentenceLLM

from llm_wiki_eval.bench import ragas_baseline
from llm_wiki_eval.checks import expected_tokens
from llm_wiki_eval.cli import main
from llm_wiki_eval.core import BrokenAnswerError, LLMCall, NotJudgedReason

pytest.importorskip("ragas", reason="needs the baselines extra")


@dataclass
class StubLLM:
    """Breaks any answer into these statements, with these Ragas verdicts."""

    statements: dict[str, int]
    name: str = "stub"
    prompts: list[str] = field(default_factory=list[str])
    calls_made: tuple[LLMCall, ...] = ()

    def generate[T: BaseModel](self, prompt: str, schema: type[T], *, shared: str = "") -> T:
        self.prompts.append(prompt)
        if len(self.prompts) == 1:
            return schema.model_validate({"statements": list(self.statements)})
        verdicts = [
            {"statement": statement, "reason": "Because.", "verdict": verdict}
            for statement, verdict in self.statements.items()
        ]
        return schema.model_validate({"statements": verdicts})


def faithfulness(llm: StubLLM) -> float | None:
    baseline = ragas_baseline(llm)
    assert baseline is not None
    return baseline.faithfulness("What?", "Widgets are blue and round.", ["Blue.", "Square."])


def test_scores_the_share_of_statements_the_contexts_support() -> None:
    llm = StubLLM({"Widgets are blue.": 1, "Widgets are round.": 0})

    assert faithfulness(llm) == 0.5
    generation, verdicts = llm.prompts
    assert "Widgets are blue and round." in generation
    assert "Blue.\\nSquare." in verdicts


def test_has_no_score_for_an_answer_without_statements() -> None:
    assert faithfulness(StubLLM({})) is None


@pytest.mark.parametrize(
    ("value", "off"), [(None, True), ("", True), ("1", True), ("true", True), ("false", False)]
)
def test_telemetry_is_off_unless_the_user_turns_it_on(
    monkeypatch: pytest.MonkeyPatch, value: str | None, off: bool
) -> None:
    analytics = importlib.import_module("ragas._analytics")
    monkeypatch.setenv("RAGAS_DO_NOT_TRACK", value or "")
    if value is None:
        monkeypatch.delenv("RAGAS_DO_NOT_TRACK")
    analytics.do_not_track.cache_clear()

    ragas_baseline(StubLLM({}))

    assert analytics.do_not_track() is off
    analytics.do_not_track.cache_clear()


def test_prompt_sizes_are_on_record() -> None:
    """The estimate counts Ragas's prompts at these sizes; a Ragas upgrade may change them."""
    llm = StubLLM({"": 1})
    baseline = ragas_baseline(llm)
    assert baseline is not None

    baseline.faithfulness("?", "?", ["?"])

    expected = baseline.expected_calls(answer_chars=1, context_chars=1)
    for prompt, call in zip(llm.prompts, expected, strict=True):
        assert abs(expected_tokens(len(prompt)) - call.input_tokens) <= call.input_tokens / 10


class RagasLLM(SentenceLLM):
    """Takes every answer for one statement, which the contexts do not support."""

    def generate[T: BaseModel](self, prompt: str, schema: type[T], *, shared: str = "") -> T:
        if schema.__name__ == "StatementGeneratorOutput":
            return schema.model_validate({"statements": ["It is so."]})
        if schema.__name__ == "NLIStatementOutput":
            verdict = {"statement": "It is so.", "reason": "No.", "verdict": 0}
            return schema.model_validate({"statements": [verdict]})
        return super().generate(prompt, schema)


def test_bench_adds_ragas_when_it_is_installed(
    make_wiki: MakeWiki, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    out = tmp_path / "out"

    status = main(
        ["bench", str(make_wiki(FILES)), "-o", str(out), "--yes", "--faults-per-type", "2"],
        make_providers=lambda _: providers_with(RagasLLM()),
    )

    assert status == 0
    assert "Ragas recall" in capsys.readouterr().out
    baseline = json.loads((out / "bench.json").read_text(encoding="utf-8"))["runs"][0]["baseline"]
    assert baseline["name"] == "Ragas"
    assert all(score["recall"] == 1.0 for score in baseline["scores"].values())
    assert baseline["clean"]["false_alarm_rate"] == 1.0


def test_a_broken_answer_comes_back_as_such() -> None:
    """So that `bench` can tell it from an error that should stop the run."""

    class BrokenLLM(StubLLM):
        def generate[T: BaseModel](self, prompt: str, schema: type[T], *, shared: str = "") -> T:
            raise BrokenAnswerError(NotJudgedReason.REFUSED_ANSWER)

    with pytest.raises(BrokenAnswerError):
        faithfulness(BrokenLLM({}))
