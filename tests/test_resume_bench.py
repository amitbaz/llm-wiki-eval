"""An interrupted `bench` resumes where it stopped."""

import json
from pathlib import Path
from typing import Any, cast

import pytest
from conftest import MakeWiki, tree_hash
from fakes import FakeBaseline, providers_with
from test_bench import FILES, SentenceLLM, read

from llm_wiki_eval.checks import claims
from llm_wiki_eval.cli import main
from llm_wiki_eval.cli.main import DEFAULT_CONCURRENCY
from llm_wiki_eval.cli.providers import ProviderError
from llm_wiki_eval.core import Providers
from llm_wiki_eval.judge import comparison

ALPHA, BETA = "wiki/press/alpha.md", "wiki/press/beta.md"
RESUMES, HOW_TO_RESUME = "interrupted run is saved", "Run the same command again to resume"
EVERYTHING = ("--seed", "7,8", "--retrieval", "both")


class Bench:
    """`bench` on the press Wiki with two labels and a baseline."""

    def __init__(self, make_wiki: MakeWiki, tmp_path: Path) -> None:
        self.wiki = make_wiki(FILES)
        self.out = tmp_path / "out"
        self.labels = tmp_path / "labels.json"
        self.write_labels("Read by a human.")
        self.baseline = FakeBaseline(low=("oak",))

    def write_labels(self, reason: str) -> None:
        labels: list[dict[str, Any]] = [
            {
                "claim": quote,
                "article": article,
                "article_quote": quote,
                "comparative": False,
                "verdict": "not_found",
                "reason": reason,
                "evidence": [],
                "proposed_by": {"model": "some-model-1", "agent": "codex"},
                "verified_by": "human",
            }
            for article, quote in (
                (ALPHA, "The trays are emptied weekly."),
                (BETA, "Apprentices must wear gloves."),
            )
        ]
        self.labels.write_text(json.dumps({"schema_version": 1, "labels": labels}), "utf-8")

    def __call__(self, llm: SentenceLLM, *options: str) -> int:
        self.baseline.llm = llm

        def make_providers(model: str) -> Providers:
            llm.name = model
            return providers_with(llm)

        return main(
            [
                *("bench", str(self.wiki), "-o", str(self.out), "--yes"),
                *("--faults-per-type", "2", "--labels", str(self.labels), *options),
            ],
            make_providers=make_providers,
            make_baseline=lambda _: self.baseline,
        )

    @property
    def outputs(self) -> dict[str, Any]:
        """Every file written, without the clock and what depends on the prompt cache, which the
        provider may have dropped before a run resumes."""
        return {
            path.relative_to(self.out).as_posix(): _steady(read(path))
            for path in sorted(self.out.rglob("*.json"))
        }


def _steady(value: Any) -> Any:
    if isinstance(value, list):
        return list(map(_steady, cast(list[Any], value)))
    if not isinstance(value, dict):
        return value
    varying = {"duration_seconds", "cost_usd", "cache_write_tokens", "cache_read_tokens"}
    fields = cast(dict[str, Any], value)
    return {name: _steady(each) for name, each in fields.items() if name not in varying}


def stopping(after: int) -> SentenceLLM:
    llm = SentenceLLM()
    llm.fail_after, llm.error = after, ProviderError("connection lost")
    return llm


@pytest.fixture
def bench(make_wiki: MakeWiki, tmp_path: Path) -> Bench:
    return Bench(make_wiki, tmp_path)


@pytest.mark.parametrize("share", [0, 0.01, 0.1, 0.3, 0.5, 0.7, 0.9, 0.999])
def test_a_resumed_run_gives_the_results_of_an_uninterrupted_one(
    bench: Bench, capsys: pytest.CaptureFixture[str], share: float
) -> None:
    """With everything `bench` can do, stopped in the labels, the copies or the baseline."""
    before = tree_hash(bench.wiki)
    whole = SentenceLLM()
    assert bench(whole, *EVERYTHING) == 0
    expected = bench.outputs
    capsys.readouterr()
    first = stopping(int(share * whole.calls))

    assert bench(first, *EVERYTHING) == 2
    err = capsys.readouterr().err
    assert HOW_TO_RESUME in err
    assert RESUMES not in err
    resumed = SentenceLLM()
    assert bench(resumed, *EVERYTHING) == 0

    assert RESUMES in capsys.readouterr().err
    assert bench.outputs == expected
    # At most the first call of each Claim that was between its two Raw Sources is made again.
    made_again = first.calls + resumed.calls - whole.calls
    assert 0 <= made_again <= 4 * DEFAULT_CONCURRENCY
    assert tree_hash(bench.wiki) == before


def test_the_recorded_cost_and_time_include_those_before_the_interruption(bench: Bench) -> None:
    whole = SentenceLLM()
    bench(whole)
    [run] = bench.outputs["bench.json"]["runs"]
    calls = run["usage"]["llm_calls"] + run["baseline"]["usage"]["llm_calls"]

    bench(stopping(whole.calls - 1))
    last = SentenceLLM()
    bench(last)

    assert last.calls == 1
    [run] = read(bench.out / "bench.json")["runs"]
    assert run["usage"]["llm_calls"] + run["baseline"]["usage"]["llm_calls"] == calls
    assert run["usage"]["cost_usd"] > 0
    assert run["baseline"]["usage"]["cost_usd"] > 0


def test_a_run_can_be_interrupted_more_than_once(bench: Bench) -> None:
    whole = SentenceLLM()
    bench(whole)
    expected = bench.outputs

    for calls in (5, 10, 15):
        assert bench(stopping(calls)) == 2
    assert bench(SentenceLLM()) == 0

    assert bench.outputs == expected


def test_a_finished_run_is_not_reused(
    bench: Bench, cache_dir: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    """Two runs of one Benchmark must be independent, to show how much results vary."""
    first = SentenceLLM()
    bench(stopping(9))
    bench(first)
    assert list((cache_dir / "checkpoints").iterdir()) == []
    capsys.readouterr()
    second = SentenceLLM(wrong=("trays",))

    bench(second)

    assert RESUMES not in capsys.readouterr().err
    fresh = SentenceLLM()
    bench(fresh)
    assert second.calls == fresh.calls
    assert first.calls < fresh.calls


@pytest.mark.parametrize(
    "changed",
    [
        ("--model", "claude-sonnet-5-5"),
        ("--extraction-model", "claude-sonnet-5-5"),
        ("--seed", "9"),
        ("--faults-per-type", "1"),
        ("--retrieval", "full-context"),
        "labels",
        "article",
        "raw source",
        "output",
        "baseline",
        "extraction prompt",
        "judge prompt",
    ],
)
def test_does_not_resume_from_other_work(
    bench: Bench,
    capsys: pytest.CaptureFixture[str],
    monkeypatch: pytest.MonkeyPatch,
    changed: str | tuple[str, str],
) -> None:
    bench(stopping(20))
    capsys.readouterr()
    options: tuple[str, ...] = ()
    if isinstance(changed, tuple):
        options = changed
    elif changed == "labels":
        bench.write_labels("Read again.")
    elif changed == "output":
        bench.out = bench.out.with_name("other")
    elif changed == "baseline":
        bench.baseline.version = "2"
    elif changed == "extraction prompt":
        prompt = claims._EXTRACT_PROMPT  # pyright: ignore[reportPrivateUsage]
        monkeypatch.setattr(claims, "_EXTRACT_PROMPT", f"Be careful.\n{prompt}")
    elif changed == "judge prompt":
        prompt = comparison._SOURCES_PROMPT  # pyright: ignore[reportPrivateUsage]
        monkeypatch.setattr(comparison, "_SOURCES_PROMPT", f"Be careful.\n{prompt}")
    else:
        path = bench.wiki / (ALPHA if changed == "article" else "raw/press/two.md")
        path.write_text(path.read_text("utf-8") + "\nMore.\n", "utf-8")

    assert bench(SentenceLLM(), *options) == 0

    assert RESUMES not in capsys.readouterr().err


def test_a_run_stopped_with_ctrl_c_says_how_to_resume(
    bench: Bench, capsys: pytest.CaptureFixture[str]
) -> None:
    llm = stopping(9)
    llm.error = KeyboardInterrupt()

    assert bench(llm) == 130

    assert HOW_TO_RESUME in capsys.readouterr().err
    assert bench(SentenceLLM()) == 0
    assert RESUMES in capsys.readouterr().err


def test_ctrl_c_before_anything_is_judged_does_not_speak_of_saved_claims(
    bench: Bench, capsys: pytest.CaptureFixture[str]
) -> None:
    def interrupted(question: str) -> bool:
        raise KeyboardInterrupt

    status = main(
        ["bench", str(bench.wiki), "-o", str(bench.out)],
        make_providers=lambda _: providers_with(SentenceLLM()),
        make_baseline=lambda _: None,
        ask=interrupted,
    )

    assert status == 130
    assert HOW_TO_RESUME not in capsys.readouterr().err
