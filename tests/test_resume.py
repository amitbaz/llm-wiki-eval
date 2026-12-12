"""An interrupted `eval` resumes where it stopped."""

import itertools
import json
from pathlib import Path
from typing import Any

import pytest
from conftest import RAW, MakeWiki, tree_hash
from fakes import CONTRADICTED, NOT_FOUND, FakeLLM, InterruptedRunError, providers_with
from langgraph.checkpoint.sqlite import SqliteSaver

from llm_wiki_eval.cli import CheckError, evaluate, main
from llm_wiki_eval.cli.providers import ProviderError
from llm_wiki_eval.core import RetrievalMode

ALPHA = """# Alpha

> Raw: [one](../raw/one.md); [two](../raw/two.md)

Widgets are blue.
Widgets are round.
Widgets are heavy.
"""
BETA = "# Beta\n\n> Raw: [one](../raw/one.md)\n\nGadgets are red.\n"
TWO = "# Two\n\nWidgets are green.\n"
THREE = "# Three\n\nGadgets come in red.\n"
"""Linked by no Article; supports Beta's Claim."""
CALLS = 1 + 3 * 2 + 1 + 1 + 2
"""Each Article's extraction, then each Claim against each linked Raw Source. Beta's is Not Found
there, so its query is reformulated and it is judged against `THREE`."""


def a_wiki(make_wiki: MakeWiki) -> Path:
    return make_wiki(
        {
            "wiki/alpha.md": ALPHA,
            "wiki/beta.md": BETA,
            "raw/one.md": RAW,
            "raw/two.md": TWO,
            "raw/three.md": THREE,
        }
    )


def an_llm(fail_after: int | None = None, name: str = "claude-haiku-5-5") -> FakeLLM:
    return FakeLLM(
        name=name,
        claims={
            "# Alpha": [
                ("Widgets are blue.", "Widgets are blue."),
                ("Widgets are round.", "Widgets are round."),
                ("Widgets are heavy.", "Widgets are heavy."),
            ],
            "# Beta": [("Gadgets are red.", "Gadgets are red.")],
        },
        verdicts={
            ("Widgets are blue.", "Widgets are green."): (CONTRADICTED, "They are green."),
            ("Gadgets are red.", "Widgets are blue."): (NOT_FOUND, "No gadgets."),
        },
        fail_after=fail_after,
    )


def findings(output_dir: Path) -> dict[str, Any]:
    """`findings.json` without the clock readings, and without what depends on the provider still
    having a prompt cached."""
    document = json.loads((output_dir / "findings.json").read_text(encoding="utf-8"))
    for value in ("duration_seconds", "cache_write_tokens", "cache_read_tokens", "cost_usd"):
        document["usage"].pop(value, None)
    del document["produced_by"]["started_at"]
    return document


def interrupt(wiki: Path, out: Path, fail_after: int, **options: Any) -> None:
    with pytest.raises(InterruptedRunError):
        evaluate(wiki, providers=providers_with(an_llm(fail_after)), output_dir=out, **options)


def checkpoints(cache_dir: Path) -> list[Path]:
    return list((cache_dir / "checkpoints").glob("*"))


@pytest.mark.parametrize("retrieval", RetrievalMode)
@pytest.mark.parametrize("fail_after", range(CALLS))
def test_a_resumed_run_gives_the_findings_of_an_uninterrupted_one(
    make_wiki: MakeWiki, tmp_path: Path, fail_after: int, retrieval: RetrievalMode
) -> None:
    wiki = a_wiki(make_wiki)
    whole, resumed = tmp_path / "whole", tmp_path / "resumed"
    uninterrupted = an_llm()
    evaluate(wiki, providers=providers_with(uninterrupted), output_dir=whole, retrieval=retrieval)
    assert uninterrupted.calls == CALLS

    interrupt(wiki, resumed, fail_after, retrieval=retrieval)
    evaluate(wiki, providers=providers_with(an_llm()), output_dir=resumed, retrieval=retrieval)

    assert findings(resumed) == findings(whole)
    assert [finding["type"] for finding in findings(resumed)["findings"]] == [
        "blended_contradiction",
        "misattributed_claim",
    ]


@pytest.mark.parametrize("method", ["put", "put_writes"])
@pytest.mark.parametrize("saved", [False, True])
def test_resumes_from_an_interruption_around_any_checkpoint_write(
    make_wiki: MakeWiki, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, method: str, saved: bool
) -> None:
    """A step's results and the checkpoint after it are written separately, so a run can stop
    between the two."""
    wiki = a_wiki(make_wiki)
    whole, resumed = tmp_path / "whole", tmp_path / "resumed"
    evaluate(wiki, providers=providers_with(an_llm()), output_dir=whole)
    write = getattr(SqliteSaver, method)

    def interrupted_at(nth: int) -> bool:
        """Whether the run got as far as its nth write, and so was interrupted."""
        writes = itertools.count()

        def cut_short(*args: Any, **kwargs: Any) -> Any:
            number = next(writes)
            if number < nth or (number == nth and saved):
                result = write(*args, **kwargs)
                if number < nth:
                    return result
            raise InterruptedRunError

        with monkeypatch.context() as patch:
            patch.setattr(SqliteSaver, method, cut_short)
            try:
                evaluate(wiki, providers=providers_with(an_llm()), output_dir=resumed)
            except InterruptedRunError:
                return True
        return False

    interruptions = 0
    while interrupted_at(interruptions):
        evaluate(wiki, providers=providers_with(an_llm()), output_dir=resumed)
        assert findings(resumed) == findings(whole), f"interrupted at write {interruptions}"
        interruptions += 1
    assert interruptions > CALLS


@pytest.mark.parametrize("concurrency", [1, 4])
@pytest.mark.parametrize("fail_after", range(1, CALLS))
def test_no_answered_question_is_asked_again(
    make_wiki: MakeWiki, tmp_path: Path, fail_after: int, concurrency: int
) -> None:
    """Also when a Claim is cut short between two of the Raw Sources it is judged against."""
    wiki, out = a_wiki(make_wiki), tmp_path / "out"
    first, second = an_llm(fail_after), an_llm()
    with pytest.raises(InterruptedRunError):
        evaluate(wiki, providers=providers_with(first), output_dir=out, concurrency=concurrency)

    evaluate(wiki, providers=providers_with(second), output_dir=out, concurrency=concurrency)

    assert not set(first.prompts) & set(second.prompts)
    assert first.calls + second.calls == CALLS
    assert findings(out)["usage"]["llm_calls"] == CALLS


def test_the_search_of_other_raw_sources_resumes_at_the_next_one(
    make_wiki: MakeWiki, tmp_path: Path
) -> None:
    """Three others are searched for Beta's Claim, and none supports it."""
    others = {f"raw/other-{n}.md": f"# Other {n}\n\nGadgets come in red {n}.\n" for n in range(3)}
    wiki, out = make_wiki({"wiki/beta.md": BETA, "raw/one.md": RAW, **others}), tmp_path / "out"

    def rejecting(fail_after: int | None = None) -> FakeLLM:
        llm = an_llm(fail_after)
        for marker in ("Widgets are blue.", *(f"come in red {n}" for n in range(3))):
            llm.verdicts["Gadgets are red.", marker] = (NOT_FOUND, "No.")
        return llm

    whole = rejecting()
    evaluate(wiki, providers=providers_with(whole), output_dir=tmp_path / "whole")
    first, second = rejecting(whole.calls - 1), rejecting()
    with pytest.raises(InterruptedRunError):
        evaluate(wiki, providers=providers_with(first), output_dir=out)

    evaluate(wiki, providers=providers_with(second), output_dir=out)

    assert second.calls == 1
    assert findings(out) == findings(tmp_path / "whole")


def test_checkpoints_are_kept_in_the_cache_until_the_run_succeeds(
    make_wiki: MakeWiki, tmp_path: Path, cache_dir: Path
) -> None:
    wiki = a_wiki(make_wiki)
    before = tree_hash(wiki)

    interrupt(wiki, tmp_path / "out", 4)
    assert checkpoints(cache_dir)
    assert tree_hash(wiki) == before

    evaluate(wiki, providers=providers_with(an_llm()), output_dir=tmp_path / "out")
    assert checkpoints(cache_dir) == []
    assert tree_hash(wiki) == before


def test_a_run_after_a_successful_one_starts_over(make_wiki: MakeWiki, tmp_path: Path) -> None:
    wiki = a_wiki(make_wiki)
    evaluate(wiki, providers=providers_with(an_llm()), output_dir=tmp_path / "out")
    llm = an_llm()

    evaluate(wiki, providers=providers_with(llm), output_dir=tmp_path / "out")

    assert llm.calls == CALLS


@pytest.mark.parametrize("changed", ["wiki/alpha.md", "raw/one.md", "model", "retrieval"])
def test_a_run_that_would_judge_differently_does_not_resume(
    make_wiki: MakeWiki, tmp_path: Path, changed: str
) -> None:
    wiki = a_wiki(make_wiki)
    interrupt(wiki, tmp_path / "out", 4)
    if changed.endswith(".md"):
        path = wiki / changed
        path.write_text(path.read_text(encoding="utf-8") + "\nMore.\n", encoding="utf-8")
    llm = an_llm(name="other" if changed == "model" else "claude-haiku-5-5")
    retrieval = RetrievalMode.FULL_CONTEXT if changed == "retrieval" else RetrievalMode.HYBRID

    evaluate(wiki, providers=providers_with(llm), output_dir=tmp_path / "out", retrieval=retrieval)

    assert llm.calls == CALLS


def test_refuses_a_cache_directory_inside_the_wiki_in_full_context_mode(
    make_wiki: MakeWiki, tmp_path: Path
) -> None:
    wiki = a_wiki(make_wiki)
    before = tree_hash(wiki)

    with pytest.raises(CheckError, match="inside the Wiki"):
        evaluate(
            wiki,
            providers=providers_with(an_llm()),
            output_dir=tmp_path / "out",
            retrieval=RetrievalMode.FULL_CONTEXT,
            cache_dir=wiki / ".cache",
        )

    assert tree_hash(wiki) == before


def test_cache_clear_removes_the_checkpoints_of_interrupted_runs(
    make_wiki: MakeWiki, tmp_path: Path, cache_dir: Path
) -> None:
    interrupt(a_wiki(make_wiki), tmp_path / "out", 4)

    assert main(["cache", "clear"]) == 0

    assert not cache_dir.exists()


def test_says_how_to_resume_and_that_it_resumes(
    make_wiki: MakeWiki, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    run = ["eval", str(a_wiki(make_wiki)), "-o", str(tmp_path / "out"), "--yes"]

    def attempt(llm: FakeLLM) -> tuple[int, str]:
        status = main(run, make_providers=lambda _: providers_with(llm))
        return status, capsys.readouterr().err

    cut_short = an_llm(4)
    cut_short.error = ProviderError("connection lost")

    status, err = attempt(cut_short)
    assert status == 2
    assert "Run the same command again to resume" in err
    assert "interrupted run is saved" not in err

    status, err = attempt(an_llm())
    assert status == 0
    assert "interrupted run is saved" in err
