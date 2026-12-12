"""The judge compared with sentences from RAGTruth, by `labels judge --ragtruth`."""

import json
from pathlib import Path
from typing import Any

import pytest
from conftest import MakeWiki
from fakes import CONTRADICTED, NOT_FOUND, FakeLLM, providers_with
from test_judge_labels import FILES, SUPPORTED_LABEL

from llm_wiki_eval.cli import main
from llm_wiki_eval.cli.providers import ProviderError

FIRE = "The fire at the mill began on Monday."
CAUSE = "Faulty wiring started the fire at the mill."
HURT = "Nobody was hurt in the fire at the mill."
SOURCE = "A fire broke out at the mill on Tuesday. No one was injured."


def sentence(claim: str, response: str, *marks: dict[str, Any], **changes: Any) -> dict[str, Any]:
    return {
        "response": response,
        "start": 0,
        "model": "some-model-7b",
        "source": "77",
        "marks": marks,
        "sentence": claim,
        "claim": claim,
        "rewording": None,
    } | changes


def mark(label_type: str, text: str, note: str) -> dict[str, Any]:
    return {"label_type": label_type, "text": text, "note": note, "implicit_true": False}


TUESDAY = mark("Evident Conflict", "Monday", "The source says Tuesday.")
NO_CAUSE = mark("Subtle Baseless Info", "Faulty wiring", "No cause is given.")
CONFLICTING = sentence(FIRE, "101", TUESDAY)
BASELESS = sentence(CAUSE, "102", NO_CAUSE)
UNMARKED = sentence(HURT, "103", sentence="Nobody was hurt in it.", rewording='"it" is the fire.')


class Run:
    """`labels judge --ragtruth`, with the sentences and LLM given."""

    def __init__(self, tmp_path: Path) -> None:
        self.out = tmp_path / "out"
        self.selection = tmp_path / "selection.json"

    def __call__(
        self,
        *sentences: dict[str, Any],
        llm: FakeLLM,
        labels: tuple[str, ...] = (),
        options: tuple[str, ...] = ("--yes",),
        **changes: Any,
    ) -> int:
        document = {
            "schema_version": 1,
            "dataset": "https://github.com/ParticleMedia/RAGTruth",
            "commit": "abc123",
            "licence": "MIT License, Copyright (c) 2023 Particle Media",
            "sources": {"77": {"task": "Summary", "question": None, "text": SOURCE}},
            "sentences": sentences,
        } | changes
        self.selection.write_text(json.dumps(document), encoding="utf-8")
        return main(
            [
                *("labels", "judge", *labels, "--ragtruth", str(self.selection)),
                *("-o", str(self.out), *options),
            ],
            make_providers=lambda _: providers_with(llm),
            ask=lambda _: False,
        )

    @property
    def results(self) -> Any:
        return json.loads((self.out / "judge-results.json").read_text("utf-8"))

    @property
    def report(self) -> str:
        return (self.out / "judge-results.md").read_text("utf-8")


@pytest.fixture
def judge(tmp_path: Path) -> Run:
    return Run(tmp_path)


def test_conflicting_counts_as_contradicted_and_baseless_as_not_found(
    judge: Run, capsys: pytest.CaptureFixture[str]
) -> None:
    llm = FakeLLM(
        verdicts={
            (FIRE, SOURCE): (CONTRADICTED, "It was Tuesday."),
            (CAUSE, SOURCE): (NOT_FOUND, "No cause is given."),
        }
    )

    assert judge(CONFLICTING, BASELESS, UNMARKED, llm=llm) == 0

    score = judge.results["ragtruth"]
    assert score["verdicts"] == {"supported": 1, "contradicted": 1, "not_found": 1}
    assert score["disagreements"] == []
    assert (score["unsupported_caught"], score["supported_passed"]) == (2, 1)
    assert llm.calls == 3
    printed = capsys.readouterr().out
    assert "3 RAGTruth sentences: 1 supported, 1 contradicted, 1 not found" in printed
    assert "Unsupported Claims caught: 2 of 2 (100%)" in printed


def test_a_disagreement_is_listed_with_what_the_annotators_marked(
    judge: Run,
) -> None:
    judge(CONFLICTING, UNMARKED, llm=FakeLLM())

    [found] = judge.results["ragtruth"]["disagreements"]
    assert (found["expected"], found["judged"]) == ("contradicted", "supported")
    assert found["claim"]["location"]["path"] == "RAGTruth response 101 (some-model-7b)"
    for text in (
        "## RAGTruth",
        FIRE,
        'Marked as Evident Conflict: "Monday".',
        "`RAGTruth source 77`",
    ):
        assert text in judge.report
    assert "## Labeled Claims" not in judge.report


def test_the_results_name_the_source_text_but_never_hold_it(judge: Run) -> None:
    judge(CONFLICTING, BASELESS, llm=FakeLLM())

    assert len(judge.results["ragtruth"]["disagreements"]) == 2
    assert judge.results["ragtruth"]["raw_sources"] == {}
    for file in judge.out.iterdir():
        written = file.read_text("utf-8")
        assert SOURCE not in written
        assert "The source says Tuesday." not in written  # A note may quote the source text.


def test_a_missing_selection_says_how_to_build_it(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    llm = FakeLLM()

    status = main(
        ["labels", "judge", "--ragtruth", str(tmp_path / "selection.json"), "--yes"],
        make_providers=lambda _: providers_with(llm),
    )

    assert status == 2
    assert "uv run python scripts/select_ragtruth.py" in capsys.readouterr().err
    assert llm.calls == 0


def test_the_reworded_claim_is_judged_and_the_original_sentence_reported(judge: Run) -> None:
    llm = FakeLLM(verdicts={(HURT, SOURCE): (NOT_FOUND, "Not stated.")})

    judge(UNMARKED, llm=llm)

    [prompt] = llm.prompts
    assert HURT in prompt
    assert "Nobody was hurt in it." not in prompt
    [found] = judge.results["ragtruth"]["disagreements"]
    assert found["claim"]["article_quote"] == "Nobody was hurt in it."
    assert "Nobody was hurt in it." in judge.report


def test_labeled_claims_and_ragtruth_are_reported_apart(
    judge: Run, make_wiki: MakeWiki, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    labels = tmp_path / "labels.json"
    labels.write_text(json.dumps({"schema_version": 1, "labels": [SUPPORTED_LABEL]}), "utf-8")

    status = judge(
        CONFLICTING, BASELESS, llm=FakeLLM(), labels=(str(make_wiki(FILES)), str(labels))
    )

    assert status == 0
    results = judge.results
    assert (results["labels"]["claims"], results["labels"]["usage"]["llm_calls"]) == (1, 2)
    assert (results["ragtruth"]["claims"], results["ragtruth"]["usage"]["llm_calls"]) == (2, 2)
    assert (results["labels"]["caught_share"], results["ragtruth"]["caught_share"]) == (None, 0)
    assert judge.report.index("## Labeled Claims") < judge.report.index("## RAGTruth")
    printed = capsys.readouterr().out
    assert "1 human-verified labels: 1 supported" in printed
    assert "2 RAGTruth sentences: 1 contradicted, 1 not found" in printed


def test_the_estimate_counts_ragtruth_apart_and_a_dry_run_judges_nothing(
    judge: Run, capsys: pytest.CaptureFixture[str]
) -> None:
    llm = FakeLLM()

    assert judge(CONFLICTING, BASELESS, llm=llm, options=("--dry-run",)) == 0

    printed = capsys.readouterr().out
    assert "RAGTruth sentences: 2" in printed
    assert "Labeled Claims" not in printed
    assert "LLM calls:          2 " in printed
    assert llm.calls == 0
    assert not judge.out.exists()


@pytest.mark.parametrize(
    ("sentences", "problem"),
    [
        ((CONFLICTING | {"source": "78"},), "sentences[0]: no source 78"),
        ((CONFLICTING, CONFLICTING), "sentences[1]: the same sentence is already in sentences[0]"),
        ((CONFLICTING | {"marks": [NO_CAUSE]},), "sentences[0]: marks[0].text is not in"),
        (
            (sentence(FIRE, "1", TUESDAY, NO_CAUSE | {"text": "fire"}),),
            "sentences[0]: marked as both conflicting and baseless",
        ),
        ((UNMARKED | {"rewording": None},), "sentences[0]: the claim differs from the sentence"),
        ((CONFLICTING | {"marks": [TUESDAY | {"label_type": "Odd"}]},), "sentences[0].marks[0]"),
        ((), "sentences"),
    ],
)
def test_refuses_a_broken_selection_before_any_llm_call(
    judge: Run,
    capsys: pytest.CaptureFixture[str],
    sentences: tuple[dict[str, Any], ...],
    problem: str,
) -> None:
    llm = FakeLLM()

    assert judge(*sentences, llm=llm) == 2

    assert problem in capsys.readouterr().err
    assert llm.calls == 0
    assert not judge.out.exists()


@pytest.mark.parametrize("given", [(), ("some-wiki",)])
def test_needs_a_wiki_with_its_labels_or_ragtruth(
    given: tuple[str, ...], capsys: pytest.CaptureFixture[str]
) -> None:
    with pytest.raises(SystemExit) as stopped:
        main(["labels", "judge", *given])

    assert stopped.value.code == 2
    assert "wiki_root and labels_file" in capsys.readouterr().err


@pytest.mark.parametrize("fail_after", range(5))
def test_an_interrupted_run_resumes_in_the_labels_or_in_ragtruth(
    judge: Run,
    make_wiki: MakeWiki,
    tmp_path: Path,
    cache_dir: Path,
    capsys: pytest.CaptureFixture[str],
    fail_after: int,
) -> None:
    """Two calls for the label and one for each of three sentences."""
    labels = tmp_path / "labels.json"
    labels.write_text(json.dumps({"schema_version": 1, "labels": [SUPPORTED_LABEL]}), "utf-8")

    def attempt(fail_after: int | None = None) -> FakeLLM:
        llm = FakeLLM(
            verdicts={(FIRE, SOURCE): (CONTRADICTED, "It was Tuesday.")},
            fail_after=fail_after,
            error=ProviderError("connection lost"),
        )
        wiki_and_labels = (str(tmp_path / "my-wiki"), str(labels))
        judge(CONFLICTING, BASELESS, UNMARKED, llm=llm, labels=wiki_and_labels)
        return llm

    def results() -> Any:
        found = judge.results
        for score in (found["labels"], found["ragtruth"]):
            for name in ("duration_seconds", "cache_write_tokens", "cache_read_tokens"):
                del score["usage"][name]
        return found

    make_wiki(FILES)
    assert attempt().calls == 5
    expected = results()
    (judge.out / "judge-results.json").unlink()

    attempt(fail_after)
    assert not (judge.out / "judge-results.json").exists()
    assert len(list((cache_dir / "checkpoints").iterdir())) == 1
    capsys.readouterr()
    resumed = attempt()

    assert "interrupted run is saved" in capsys.readouterr().err
    assert results() == expected
    # Only the first of the label's two calls is made again.
    assert resumed.calls == 5 - (0 if fail_after == 1 else fail_after)


def test_does_not_resume_from_another_selection(judge: Run) -> None:
    broken = FakeLLM(fail_after=1, error=ProviderError("connection lost"))
    judge(CONFLICTING, BASELESS, llm=broken)
    llm = FakeLLM()

    judge(CONFLICTING, UNMARKED, llm=llm)

    assert llm.calls == 2
