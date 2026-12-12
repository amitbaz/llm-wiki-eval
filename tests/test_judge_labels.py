"""The judge's Verdict compared with Labeled Claims, by `labels judge` and `bench --labels`."""

import json
from pathlib import Path
from typing import Any

import pytest
from conftest import MakeWiki
from fakes import FakeLLM, providers_with

from llm_wiki_eval.cli import main

ONE, TWO = "raw/one.md", "raw/two.md"
ARTICLE = """# Press

> Raw: [one](../raw/one.md); [two](../raw/two.md)

The press weighs 4,200 kilos. The motor runs on steam. The lid is green.

Both guides describe the same motor.
"""
FILES = {
    "wiki/press.md": ARTICLE,
    ONE: "# One\n\nThe press weighs 4,200 kilos. The motor is electric.\n",
    TWO: "# Two\n\nThe motor is electric.\n",
}
WEIGHT = "The press weighs 4,200 kilos."
STEAM = "The motor runs on steam."
LID = "The lid is green."
SAME = "Both guides describe the same motor."
ELECTRIC = "The motor is electric."


def label(claim: str, verdict: str, *quotes: tuple[str, str], **changes: Any) -> dict[str, Any]:
    return {
        "claim": claim,
        "article": "wiki/press.md",
        "article_quote": claim,
        "comparative": False,
        "verdict": verdict,
        "reason": f"A human read it: {claim}",
        "evidence": [{"raw_source": path, "quote": quote} for path, quote in quotes],
        "proposed_by": {"model": "some-model-1", "agent": "codex"},
        "verified_by": "human",
    } | changes


SUPPORTED_LABEL = label(WEIGHT, "supported", (ONE, WEIGHT))
CONTRADICTED_LABEL = label(STEAM, "contradicted", (ONE, ELECTRIC), (TWO, ELECTRIC))
NOT_FOUND_LABEL = label(LID, "not_found")
COMPARATIVE_LABEL = label(SAME, "supported", (ONE, ELECTRIC), (TWO, ELECTRIC), comparative=True)


class Run:
    """`labels judge` on the press Wiki, with the labels and LLM given."""

    def __init__(self, make_wiki: MakeWiki, tmp_path: Path) -> None:
        self.wiki = make_wiki(FILES)
        self.out = tmp_path / "out"
        self.labels_file = tmp_path / "labels.json"

    def __call__(
        self,
        *labels: dict[str, Any],
        llm: FakeLLM,
        options: tuple[str, ...] = ("--yes",),
        answer: bool = False,
    ) -> int:
        document = {"schema_version": 1, "labels": labels}
        self.labels_file.write_text(json.dumps(document), encoding="utf-8")
        return main(
            [
                *("labels", "judge", str(self.wiki), str(self.labels_file)),
                *("-o", str(self.out), *options),
            ],
            make_providers=lambda _: providers_with(llm),
            ask=lambda _: answer,
        )

    @property
    def results(self) -> Any:
        return json.loads((self.out / "judge-results.json").read_text("utf-8"))

    @property
    def report(self) -> str:
        return (self.out / "judge-results.md").read_text("utf-8")


@pytest.fixture
def judge(make_wiki: MakeWiki, tmp_path: Path) -> Run:
    return Run(make_wiki, tmp_path)


def test_a_judge_that_always_says_supported_catches_no_errors(
    judge: Run, capsys: pytest.CaptureFixture[str]
) -> None:
    status = judge(SUPPORTED_LABEL, CONTRADICTED_LABEL, NOT_FOUND_LABEL, llm=FakeLLM())

    assert status == 0
    labels = judge.results["labels"]
    assert (labels["unsupported_caught"], labels["unsupported"]) == (0, 2)
    assert labels["caught_share"] == 0
    assert (labels["supported_passed"], labels["supported"]) == (1, 1)
    assert labels["passed_share"] == 1
    printed = capsys.readouterr().out
    assert "Unsupported Claims caught: 0 of 2 (0%)" in printed
    assert "Supported Claims passed: 1 of 1 (100%)" in printed
