"""`labels validate` and `bench` on Labeled Claims, through the application entry points."""

import json
from pathlib import Path
from typing import Any

import pytest
from conftest import MakeWiki, tree_hash
from fakes import FakeLLM, providers_with

from llm_wiki_eval.cli import CheckError, InvalidLabelsError, bench, main, validate_labels
from llm_wiki_eval.wiki import Layout

ARTICLE = """# Press

> Raw: [one](../raw/one.md); [two](../raw/two.md)

The press weighs 4,200 kilos. The lid is
painted green. Both guides describe the same motor.
"""
FILES = {
    "wiki/press.md": ARTICLE,
    "raw/one.md": "# One\n\nThe press weighs 4,200 kilos. The motor is electric.\n",
    "raw/two.md": "# Two\n\nThe motor is electric.\n",
    "raw/unlinked.md": "# Unlinked\n\nThe press weighs 4,200 kilos.\n",
}


def label(**changes: Any) -> dict[str, Any]:
    return {
        "claim": "The press weighs 4,200 kilos.",
        "article": "wiki/press.md",
        "article_quote": "The press weighs 4,200 kilos.",
        "comparative": False,
        "verdict": "supported",
        "reason": "Stated outright.",
        "evidence": [{"raw_source": "raw/one.md", "quote": "The press weighs 4,200 kilos."}],
        "proposed_by": {"model": "some-model-1", "effort": "high", "agent": "codex"},
        "verified_by": "human",
    } | changes


def without(field: str) -> dict[str, Any]:
    return {name: value for name, value in label().items() if name != field}


def write(path: Path, *labels: dict[str, Any]) -> Path:
    path.write_text(json.dumps({"schema_version": 1, "labels": labels}), encoding="utf-8")
    return path


def problems(wiki: Path, labels: Path) -> str:
    with pytest.raises(InvalidLabelsError) as caught:
        validate_labels(wiki, labels)
    return "\n".join(caught.value.problems)


def test_accepts_labels_whose_quotes_are_verbatim(make_wiki: MakeWiki, tmp_path: Path) -> None:
    wiki = make_wiki(FILES)
    before = tree_hash(wiki)
    comparative = label(
        claim="Both guides describe the same motor.",
        article_quote="Both guides describe the same motor.",
        comparative=True,
        evidence=[
            {"raw_source": "raw/one.md", "quote": "The motor is electric."},
            {"raw_source": "raw/two.md", "quote": "The motor is electric."},
        ],
    )
    not_found = label(verdict="not_found", evidence=[], verified_by=None)
    no_effort = label(proposed_by={"model": "some-model-1", "agent": "codex"})

    document = validate_labels(
        wiki,
        write(
            tmp_path / "labels.json",
            label(),
            comparative,
            not_found | {"claim": "B."},
            no_effort | {"claim": "C."},
        ),
    )

    assert [each.comparative for each in document.labels] == [False, True, False, False]
    assert document.labels[0].proposed_by.model == "some-model-1"
    assert tree_hash(wiki) == before


@pytest.mark.parametrize(
    ("bad", "problem"),
    [
        (label(article_quote="The press weighs 4200 kilos."), "article_quote is not verbatim in"),
        (label(article_quote="The lid is painted green."), "article_quote is not verbatim in"),
        (label(article="wiki/nowhere.md"), "wiki/nowhere.md is not an Article"),
        (
            label(evidence=[{"raw_source": "raw/one.md", "quote": "It weighs 4,200 kilos."}]),
            "evidence[0].quote is not verbatim in raw/one.md",
        ),
        (
            label(evidence=[{"raw_source": "raw/nowhere.md", "quote": "The press"}]),
            "raw/nowhere.md is not a Raw Source",
        ),
        (
            label(evidence=[{"raw_source": "raw/unlinked.md", "quote": "The press weighs"}]),
            "wiki/press.md has no Raw Link to raw/unlinked.md",
        ),
        (label(evidence=[]), "a supported label needs an evidence quote"),
        (
            label(verdict="contradicted", evidence=[]),
            "a contradicted label needs an evidence quote",
        ),
        (label(article_quote=" "), "article_quote"),
        (label(proposed_by={"model": "", "agent": "codex"}), "proposed_by.model"),
        (label(proposed_by={"model": "  ", "agent": "codex"}), "proposed_by.model"),
        (label(proposed_by={"agent": "codex"}), "proposed_by.model"),
        (label(proposed_by={"model": "some-model-1"}), "proposed_by.agent"),
        (without("comparative"), "comparative"),
        (label(comparative="true"), "comparative"),
        (without("verified_by"), "verified_by"),
        (label(verdict="maybe"), "verdict"),
        (label(confidence=0.9), "confidence"),
    ],
)
def test_rejects_a_bad_label_naming_it(
    make_wiki: MakeWiki, tmp_path: Path, bad: dict[str, Any], problem: str
) -> None:
    found = problems(
        make_wiki(FILES), write(tmp_path / "labels.json", label(claim="Another."), bad)
    )

    assert "labels[1]" in found
    assert "labels[0]" not in found
    assert problem in found


@pytest.mark.parametrize("content", [b"not json", b"\xff", b'{"schema_version": 1, "labels": []}'])
def test_rejects_a_file_that_holds_no_labels(
    make_wiki: MakeWiki, tmp_path: Path, content: bytes
) -> None:
    labels = tmp_path / "labels.json"
    labels.write_bytes(content)

    assert problems(make_wiki(FILES), labels)


def test_labels_follow_the_folder_names_of_the_wiki(make_wiki: MakeWiki, tmp_path: Path) -> None:
    wiki = make_wiki(
        {"pages/press.md": "# Press\n\nIt is [old](../sources/one.md).\n", "sources/one.md": "Old."}
    )
    labels = write(
        tmp_path / "labels.json",
        label(
            article="pages/press.md",
            article_quote="It is",
            evidence=[{"raw_source": "sources/one.md", "quote": "Old."}],
        ),
    )

    document = validate_labels(
        wiki, labels, layout=Layout(wiki_dir=Path("pages"), raw_dir=Path("sources"))
    )

    assert len(document.labels) == 1


def test_command_reports_valid_labels_and_how_many_await_a_human(
    make_wiki: MakeWiki, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    labels = write(tmp_path / "labels.json", label(), label(claim="B.", verified_by=None))

    status = main(["labels", "validate", str(make_wiki(FILES)), str(labels)])

    assert status == 0
    assert "2 labels valid, 1 not verified by a human" in capsys.readouterr().out


def test_command_lists_every_problem_and_exits_1(
    make_wiki: MakeWiki, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    labels = write(
        tmp_path / "labels.json", label(article_quote="Made up."), label(claim="B.", evidence=[])
    )

    status = main(["labels", "validate", str(make_wiki(FILES)), str(labels)])

    error = capsys.readouterr().err
    assert status == 1
    assert "labels[0]" in error
    assert "labels[1]" in error


def test_command_explains_a_missing_labels_file_and_exits_2(
    make_wiki: MakeWiki, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    status = main(["labels", "validate", str(make_wiki(FILES)), str(tmp_path / "none.json")])

    assert status == 2
    assert "none.json" in capsys.readouterr().err


@pytest.mark.parametrize("verifier", [None, "claude-opus-5-5", "Human"])
def test_bench_refuses_labels_a_human_did_not_verify(
    make_wiki: MakeWiki, tmp_path: Path, verifier: str | None
) -> None:
    labels = write(tmp_path / "labels.json", label(), label(claim="B.", verified_by=verifier))
    llm = FakeLLM()

    with pytest.raises(CheckError, match=r"labels\[1\].*verified_by"):
        bench(
            make_wiki(FILES),
            providers=providers_with(llm),
            output_dir=tmp_path / "out",
            labels_file=labels,
        )

    assert llm.calls == 0
    assert not (tmp_path / "out").exists()


def test_bench_refuses_labels_with_fabricated_evidence(
    make_wiki: MakeWiki, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    fabricated = label(evidence=[{"raw_source": "raw/one.md", "quote": "Made up."}])
    labels = write(tmp_path / "labels.json", fabricated)
    llm = FakeLLM()

    status = main(
        [
            "bench",
            str(make_wiki(FILES)),
            "-o",
            str(tmp_path / "out"),
            "--labels",
            str(labels),
            "-y",
        ],
        make_providers=lambda _: providers_with(llm),
        make_baseline=lambda _: None,
    )

    assert status == 2
    assert "not verbatim in raw/one.md" in capsys.readouterr().err
    assert llm.calls == 0


def test_bench_records_the_human_verified_labels(
    make_wiki: MakeWiki, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    labels = write(
        tmp_path / "labels.json",
        label(),
        label(claim="B."),
        label(claim="C.", verdict="not_found", evidence=[]),
    )
    out = tmp_path / "out"

    status = main(
        ["bench", str(make_wiki(FILES)), "-o", str(out), "--labels", str(labels), "--yes"],
        make_providers=lambda _: providers_with(FakeLLM()),
        make_baseline=lambda _: None,
    )

    assert status == 0
    assert json.loads((out / "bench.json").read_text("utf-8"))["labels"] == {
        "claims": 3,
        "verdicts": {"supported": 2, "not_found": 1},
    }
    assert "3 human-verified labels: 2 supported, 1 not found" in capsys.readouterr().out


def test_rejects_a_claim_labeled_twice(make_wiki: MakeWiki, tmp_path: Path) -> None:
    again = label(verdict="not_found", evidence=[])

    found = problems(make_wiki(FILES), write(tmp_path / "labels.json", label(), again))

    assert found == "labels[1]: the same Claim of wiki/press.md is already in labels[0]"
