"""`labels validate` and `bench` on Labeled Claims, through the application entry points."""

import json
from pathlib import Path
from typing import Any

import pytest
from conftest import MakeWiki, tree_hash
from fakes import FakeLLM, providers_with

from llm_wiki_eval.bench import LabelsDocument, next_sample, spot_check_pool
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


def test_rejects_a_claim_labeled_twice(make_wiki: MakeWiki, tmp_path: Path) -> None:
    again = label(verdict="not_found", evidence=[])

    found = problems(make_wiki(FILES), write(tmp_path / "labels.json", label(), again))

    assert found == "labels[1]: the same Claim of wiki/press.md is already in labels[0]"


def write_v2(path: Path, labels: list[dict[str, Any]], **fields: Any) -> Path:
    """Gives each round of a `spot_check` without a `pool` the one the review page records."""
    document = {"schema_version": 2, "labels": labels} | fields
    if spot_check := fields.get("spot_check"):
        document["spot_check"] = spot_check | {"rounds": with_pools(labels, spot_check["rounds"])}
    path.write_text(json.dumps(document), encoding="utf-8")
    return path


def with_pools(
    labels: list[dict[str, Any]] | tuple[dict[str, Any], ...], rounds: list[dict[str, Any]]
) -> list[dict[str, Any]]:
    """`rounds`, each with the `pool` the review page records when the labels are as given."""
    parsed = LabelsDocument.model_validate_json(
        json.dumps({"schema_version": 2, "labels": labels}), strict=True
    ).labels
    sampled: set[int] = set()
    pooled: list[dict[str, Any]] = []
    for each in rounds:
        sampled |= set(each["sampled"])
        pooled.append({"pool": spot_check_pool(parsed, sampled)} | each)
    return pooled


def sure_labels(count: int) -> list[dict[str, Any]]:
    return [label(claim=f"Claim {index}.", verified_by=None) for index in range(count)]


def test_command_accepts_unsure_labels_and_a_spot_check_record(
    make_wiki: MakeWiki, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    unsure = label(claim="Unsure.", unsure="The guides disagree on the unit.")
    labels = write_v2(
        tmp_path / "labels.json",
        [*sure_labels(3), unsure],
        spot_check={"seed": 7, "rounds": [{"sampled": [0, 2], "rejected": 1}]},
    )

    status = main(["labels", "validate", str(make_wiki(FILES)), str(labels)])

    assert status == 0
    assert "4 labels valid, 3 not verified by a human" in capsys.readouterr().out


@pytest.mark.parametrize(
    ("rounds", "problem"),
    [
        ([{"sampled": [0, 9], "rejected": 0}], "spot_check.rounds[0].sampled: 9 is not a label"),
        ([{"sampled": [0, 3], "rejected": 0}], "spot_check.rounds[0].sampled: labels[3] is unsure"),
        (
            [{"sampled": [0, 1], "rejected": 3}],
            "spot_check.rounds[0]: 3 rejected of 2 sampled",
        ),
        (
            [{"sampled": [0, 0], "rejected": 0}],
            "spot_check.rounds[0].sampled: labels[0] was sampled before",
        ),
        (
            [{"sampled": [0, 1], "rejected": 2}, {"sampled": [1], "rejected": 0}],
            "spot_check.rounds[1].sampled: labels[1] was sampled before",
        ),
        ([{"sampled": [0], "rejected": -1}], "spot_check.rounds[0].rejected"),
        ([{"sampled": list[int](), "rejected": 0}], "spot_check.rounds[0].sampled"),
        (
            [{"sampled": [0, 1], "rejected": 0, "pool": "not a digest"}],
            "spot_check.rounds[0].pool",
        ),
    ],
)
def test_command_rejects_an_inconsistent_spot_check_naming_it(
    make_wiki: MakeWiki,
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
    rounds: list[dict[str, Any]],
    problem: str,
) -> None:
    unsure = label(claim="Unsure.", unsure="The guides disagree on the unit.")
    labels = write_v2(
        tmp_path / "labels.json",
        [*sure_labels(3), unsure],
        spot_check={"seed": 7, "rounds": rounds},
    )

    status = main(["labels", "validate", str(make_wiki(FILES)), str(labels)])

    assert status == 1
    assert problem in capsys.readouterr().err


def test_command_rejects_a_round_without_a_pool(
    make_wiki: MakeWiki, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    path = tmp_path / "labels.json"
    spot_check = {"seed": 7, "rounds": [{"sampled": [0, 1, 2], "rejected": 0}]}
    document = {"schema_version": 2, "labels": sure_labels(3), "spot_check": spot_check}
    path.write_text(json.dumps(document), encoding="utf-8")

    status = main(["labels", "validate", str(make_wiki(FILES)), str(path)])

    assert status == 1
    assert "spot_check.rounds[0].pool" in capsys.readouterr().err


def test_command_says_what_to_do_with_doubt_about_a_sampled_label(
    make_wiki: MakeWiki, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    labels = [*sure_labels(2), label(claim="Claim 2.", unsure="Unclear.", verified_by=None)]
    path = write_v2(
        tmp_path / "labels.json",
        labels,
        spot_check={
            "seed": 7,
            "rounds": with_pools(sure_labels(3), [{"sampled": [0, 1, 2], "rejected": 0}]),
        },
    )

    status = main(["labels", "validate", str(make_wiki(FILES)), str(path)])

    assert status == 1
    assert (
        "spot_check.rounds[0].sampled: labels[2] is unsure, but a sampled label must stay sure: "
        "remove its unsure and give the doubt in its reason instead"
    ) in capsys.readouterr().err


def test_command_rejects_a_round_larger_than_the_sample_size(
    make_wiki: MakeWiki, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    labels = write_v2(
        tmp_path / "labels.json",
        sure_labels(21),
        spot_check={"seed": 7, "rounds": [{"sampled": list(range(21)), "rejected": 0}]},
    )

    status = main(["labels", "validate", str(make_wiki(FILES)), str(labels)])

    assert status == 1
    assert "spot_check.rounds[0].sampled: 21 labels, more than 20" in capsys.readouterr().err


@pytest.mark.parametrize(
    ("labels", "fields", "problem"),
    [
        ([label(unsure="Unclear.")], {}, "labels[0].unsure: needs schema_version 2"),
        (
            [label()],
            {"spot_check": {"seed": 1, "rounds": []}},
            "spot_check: needs schema_version 2",
        ),
    ],
)
def test_rejects_new_fields_in_a_version_1_file(
    make_wiki: MakeWiki,
    tmp_path: Path,
    labels: list[dict[str, Any]],
    fields: dict[str, Any],
    problem: str,
) -> None:
    path = tmp_path / "labels.json"
    path.write_text(json.dumps({"schema_version": 1, "labels": labels} | fields), encoding="utf-8")

    assert problem in problems(make_wiki(FILES), path)


def approved(each: dict[str, Any]) -> dict[str, Any]:
    return each | {"verified_by": "human"}


UNSURE = label(claim="Unsure.", unsure="The guides disagree on the unit.", verified_by=None)


@pytest.mark.parametrize(
    ("labels", "rounds", "said"),
    [
        (
            [*map(approved, sure_labels(25)[:20]), *sure_labels(25)[20:], approved(UNSURE)],
            [{"sampled": list(range(20)), "rejected": 2}],
            "spot check passed: 2 of 20 sampled sure labels rejected",
        ),
        (
            [*map(approved, sure_labels(3)), approved(UNSURE)],
            [{"sampled": [0, 1, 2], "rejected": 0}],
            "spot check passed: 0 of 3 sampled sure labels rejected",
        ),
        (
            [
                *map(approved, sure_labels(25)[:3]),
                sure_labels(25)[3],
                *map(approved, sure_labels(25)[4:20]),
                *sure_labels(25)[20:],
                approved(UNSURE),
            ],
            [{"sampled": list(range(20)), "rejected": 1}],
            "spot check not passed: labels[3] was rejected in round 1 "
            "and not yet approved by a human",
        ),
        (
            [*sure_labels(25), UNSURE],
            [{"sampled": list(range(20)), "rejected": 0}],
            "spot check not passed: labels[25] is unsure and not verified by a human",
        ),
        (
            [*sure_labels(25), approved(UNSURE)],
            [],
            "spot check not passed: no round sampled yet",
        ),
        (
            [*map(approved, sure_labels(25)[:20]), *sure_labels(25)[20:], approved(UNSURE)],
            [{"sampled": list(range(20)), "rejected": 3}],
            "spot check not passed: round 1 rejected 3 of 20, more than 2: sample another round",
        ),
        (
            [*sure_labels(25), approved(UNSURE)],
            [{"sampled": list(range(19)), "rejected": 0}],
            "spot check not passed: round 1 sampled 19 sure labels, fewer than 20, yet left "
            "others unsampled",
        ),
        (
            [*map(approved, sure_labels(25)[:22]), *sure_labels(25)[22:], approved(UNSURE)],
            [{"sampled": list(range(20)), "rejected": 3}, {"sampled": [20, 21], "rejected": 0}],
            "spot check not passed: round 2 sampled 2 sure labels, fewer than 20, yet left "
            "others unsampled",
        ),
        (
            [*map(approved, sure_labels(25)), approved(UNSURE)],
            [
                {"sampled": list(range(20)), "rejected": 3},
                {"sampled": [20, 21, 22, 23, 24], "rejected": 1},
            ],
            "spot check passed: 4 of 25 sampled sure labels rejected",
        ),
        (
            [*map(approved, sure_labels(25)[:22]), *sure_labels(25)[22:], approved(UNSURE)],
            [
                {"sampled": list(range(20)), "rejected": 3},
                {"sampled": [20, 21, 22, 23, 24], "rejected": 1},
            ],
            "spot check not passed: labels[22] was rejected in round 2 "
            "and not yet approved by a human",
        ),
    ],
)
def test_command_says_whether_the_spot_check_passed(
    make_wiki: MakeWiki,
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
    labels: list[dict[str, Any]],
    rounds: list[dict[str, Any]],
    said: str,
) -> None:
    path = write_v2(tmp_path / "labels.json", labels, spot_check={"seed": 7, "rounds": rounds})

    status = main(["labels", "validate", str(make_wiki(FILES)), str(path)])

    assert status == 0
    assert said in capsys.readouterr().out


def passed_spot_check() -> tuple[list[dict[str, Any]], dict[str, Any]]:
    """25 sure labels, of which a person approved the 20 sampled, and the spot check of them."""
    labels = [*map(approved, sure_labels(25)[:20]), *sure_labels(25)[20:]]
    rounds = with_pools(labels, [{"sampled": list(range(20)), "rejected": 0}])
    return labels, {"seed": 7, "rounds": rounds}


@pytest.mark.parametrize(
    ("position", "changes"),
    [(25, label(claim="Claim 25.", verified_by=None)), (22, {"verdict": "contradicted"})],
    ids=["added", "changed"],
)
def test_sure_labels_added_or_changed_after_a_passed_spot_check_fail_it(
    make_wiki: MakeWiki,
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
    position: int,
    changes: dict[str, Any],
) -> None:
    labels, spot_check = passed_spot_check()
    if position < len(labels):
        labels[position] |= changes
    else:
        labels.append(changes)
    path = tmp_path / "labels.json"
    path.write_text(
        json.dumps({"schema_version": 2, "labels": labels, "spot_check": spot_check}),
        encoding="utf-8",
    )

    status = main(["labels", "validate", str(make_wiki(FILES)), str(path)])

    assert status == 0
    assert (
        "spot check not passed: sure labels changed or were added since round 1: open the "
        "review for another round"
    ) in capsys.readouterr().out


def test_a_round_after_new_labels_can_pass_the_spot_check_again(
    make_wiki: MakeWiki, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    labels, spot_check = passed_spot_check()
    labels += [label(claim="Claim 25.")]
    rounds = [*spot_check["rounds"], {"sampled": [20, 21, 22, 23, 24, 25], "rejected": 0}]
    labels[20:] = map(approved, labels[20:])
    path = write_v2(tmp_path / "labels.json", labels, spot_check={"seed": 7, "rounds": rounds})

    status = main(["labels", "validate", str(make_wiki(FILES)), str(path)])

    assert status == 0
    assert "spot check passed: 0 of 26 sampled sure labels rejected" in capsys.readouterr().out


def test_command_says_nothing_of_a_spot_check_when_the_file_has_none(
    make_wiki: MakeWiki, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    path = write_v2(tmp_path / "labels.json", [label(), UNSURE])

    main(["labels", "validate", str(make_wiki(FILES)), str(path)])

    assert "spot check" not in capsys.readouterr().out


def test_next_sample_draws_20_sure_labels_not_sampled_before_the_same_way_for_a_seed(
    make_wiki: MakeWiki, tmp_path: Path
) -> None:
    wiki = make_wiki(FILES)
    labels = [*sure_labels(30), UNSURE, *sure_labels(40)[30:]]

    def drawn(seed: int, rounds: list[dict[str, Any]]) -> tuple[int, ...]:
        path = write_v2(
            tmp_path / "labels.json", labels, spot_check={"seed": seed, "rounds": rounds}
        )
        return next_sample(validate_labels(wiki, path))

    first = drawn(7, [])
    second = drawn(7, [{"sampled": list(first), "rejected": 3}])

    assert len(first) == 20
    assert 30 not in first
    assert first == drawn(7, [])
    assert first != drawn(8, [])
    assert sorted(second) == sorted(set(range(41)) - set(first) - {30})
