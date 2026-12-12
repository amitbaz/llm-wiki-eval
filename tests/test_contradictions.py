"""`contradictions validate` and planting contradictions with `bench`, through the application entry
points."""

import json
import re
from pathlib import Path
from typing import Any

import pytest
from conftest import MakeWiki, tree_hash
from fakes import FakeBaseline, FakeLLM, providers_with
from test_bench import FILES, SentenceLLM, answer_key, article_in, read

from llm_wiki_eval.bench import Baseline
from llm_wiki_eval.cli import (
    CheckError,
    InvalidContradictionsError,
    bench,
    main,
    validate_contradictions,
)
from llm_wiki_eval.wiki import Layout

LID = "A green lid came with every press."
HANDLE = "Its handle is cut from oak."


def entry(**changes: Any) -> dict[str, Any]:
    return {
        "statement": LID,
        "article": "wiki/press/alpha.md",
        "after": "The trays are emptied weekly.",
        "supported_by": {"raw_source": "raw/press/one.md", "quote": "a green lid"},
        "contradicted_by": {"raw_source": "raw/press/two.md", "quote": "The lid is grey"},
        "proposed_by": {"model": "some-model-1", "effort": "high", "agent": "codex"},
        "verified_by": "human",
    } | changes


def handle(**changes: Any) -> dict[str, Any]:
    return (
        entry(
            statement=HANDLE,
            article="wiki/press/beta.md",
            after="Its belts are not waterproof.",
            supported_by={"raw_source": "raw/press/one.md", "quote": "an oak handle"},
            contradicted_by={"raw_source": "raw/press/two.md", "quote": "the handle is pine"},
        )
        | changes
    )


def write(path: Path, *entries: dict[str, Any]) -> Path:
    path.write_text(json.dumps({"schema_version": 1, "contradictions": entries}), encoding="utf-8")
    return path


def without(field: str) -> dict[str, Any]:
    return {name: value for name, value in handle().items() if name != field}


# --- The file ------------------------------------------------------------------------------------


def test_accepts_entries_whose_quotes_are_verbatim(make_wiki: MakeWiki, tmp_path: Path) -> None:
    wiki = make_wiki(FILES)
    before = tree_hash(wiki)

    document = validate_contradictions(
        wiki, write(tmp_path / "contradictions.json", entry(), handle(verified_by=None))
    )

    assert [each.statement for each in document.contradictions] == [LID, HANDLE]
    assert [each.verified_by for each in document.contradictions] == ["human", None]
    assert tree_hash(wiki) == before


ONE_QUOTE = {"raw_source": "raw/press/one.md", "quote": "an oak handle"}


@pytest.mark.parametrize(
    ("bad", "problem"),
    [
        (without("contradicted_by"), "contradicted_by"),
        (without("verified_by"), "verified_by"),
        (handle(statement=" "), "statement"),
        (handle(confidence=0.9), "confidence"),
        (handle(proposed_by={"agent": "codex"}), "proposed_by.model"),
        (handle(article="wiki/nowhere.md"), "wiki/nowhere.md is not an Article"),
        (
            handle(supported_by={"raw_source": "raw/press/one.md", "quote": "made of oak"}),
            "supported_by.quote is not verbatim in raw/press/one.md",
        ),
        (
            handle(contradicted_by={"raw_source": "raw/press/two.md", "quote": "a pine handle"}),
            "contradicted_by.quote is not verbatim in raw/press/two.md",
        ),
        (
            handle(contradicted_by={"raw_source": "raw/press/none.md", "quote": "pine"}),
            "raw/press/none.md is not a Raw Source",
        ),
        (
            handle(contradicted_by={"raw_source": "raw/press/three.md", "quote": "is pine"}),
            "wiki/press/beta.md has no Raw Link to raw/press/three.md",
        ),
        (handle(contradicted_by=ONE_QUOTE), "must be two different Raw Sources"),
        (handle(statement="In two.md the handle is oak."), "must not name its Raw Source"),
        (handle(statement="The handle is oak"), "statement must be"),
        (handle(statement="The handle is oak.\n\nIt is."), "statement must be"),
        (handle(statement="Apprentices must wear gloves."), "already in wiki/press/beta.md"),
        (handle(after="Belts are not waterproof."), "after is not verbatim in"),
        (handle(after="The"), "after is in wiki/press/beta.md more than once"),
        (handle(after="Its belts"), "after must end where a sentence"),
        (handle(after="# Beta press"), "after must end where a sentence"),
        (handle(after="Two says pine."), "is covered by a Status block"),
        (handle(after="The handle is made of oak."), "is covered by a Status block"),
    ],
)
def test_rejects_a_bad_entry_naming_it(
    make_wiki: MakeWiki, tmp_path: Path, bad: dict[str, Any], problem: str
) -> None:
    wiki = make_wiki({**FILES, "raw/press/three.md": "# Three\n\nThe handle is pine.\n"})

    with pytest.raises(InvalidContradictionsError) as caught:
        validate_contradictions(wiki, write(tmp_path / "contradictions.json", entry(), bad))

    found = "\n".join(caught.value.problems)
    assert "contradictions[1]" in found
    assert "contradictions[0]" not in found
    assert problem in found


def test_rejects_a_statement_given_twice(make_wiki: MakeWiki, tmp_path: Path) -> None:
    file = write(
        tmp_path / "contradictions.json", entry(), entry(after="The frame is made of steel.")
    )

    with pytest.raises(InvalidContradictionsError) as caught:
        validate_contradictions(make_wiki(FILES), file)

    assert caught.value.problems == (
        "contradictions[1]: the same statement for wiki/press/alpha.md is already in "
        "contradictions[0]",
    )


@pytest.mark.parametrize("content", [b"not json", b'{"schema_version": 1, "contradictions": []}'])
def test_rejects_a_file_that_holds_no_contradictions(
    make_wiki: MakeWiki, tmp_path: Path, content: bytes
) -> None:
    file = tmp_path / "contradictions.json"
    file.write_bytes(content)

    with pytest.raises(InvalidContradictionsError):
        validate_contradictions(make_wiki(FILES), file)


def test_paths_follow_the_folder_names_of_the_wiki(make_wiki: MakeWiki, tmp_path: Path) -> None:
    raw = (
        {"raw_source": "sources/a.md", "quote": "Red."},
        {
            "raw_source": "sources/b.md",
            "quote": "Blue.",
        },
    )
    wiki = make_wiki(
        {
            "pages/p.md": "# P\n\nIt is [old](../sources/a.md), or [new](../sources/b.md).\n",
            "sources/a.md": "Red.",
            "sources/b.md": "Blue.",
        }
    )
    file = write(
        tmp_path / "contradictions.json",
        entry(
            statement="It is red.",
            article="pages/p.md",
            after="or [new](../sources/b.md).",
            supported_by=raw[0],
            contradicted_by=raw[1],
        ),
    )

    document = validate_contradictions(
        wiki, file, layout=Layout(wiki_dir=Path("pages"), raw_dir=Path("sources"))
    )

    assert len(document.contradictions) == 1


def test_command_counts_the_entries_that_await_a_human(
    make_wiki: MakeWiki, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    file = write(tmp_path / "contradictions.json", entry(), handle(verified_by=None))

    status = main(["contradictions", "validate", str(make_wiki(FILES)), str(file)])

    assert status == 0
    assert "2 contradictions valid, 1 not verified by a human" in capsys.readouterr().out


def test_command_lists_every_problem_and_exits_1(
    make_wiki: MakeWiki, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    file = write(
        tmp_path / "contradictions.json", entry(after="Made up."), handle(after="Made up.")
    )

    status = main(["contradictions", "validate", str(make_wiki(FILES)), str(file)])

    error = capsys.readouterr().err
    assert status == 1
    assert "contradictions[0]" in error
    assert "contradictions[1]" in error


# --- Planting ------------------------------------------------------------------------------------


def run(
    wiki: Path,
    out: Path,
    *entries: dict[str, Any],
    llm: FakeLLM | None = None,
    seeds: tuple[int, ...] = (7,),
    baseline: Baseline | None = None,
) -> dict[str, Any]:
    """The one run of a Benchmark that plants these entries."""
    bench(
        wiki,
        providers=providers_with(llm or SentenceLLM(disputed=(LID, HANDLE))),
        output_dir=out,
        seeds=seeds,
        faults_per_type=1,
        contradictions_file=write(out.with_suffix(".json"), *entries) if entries else None,
        baseline=baseline,
    )
    [scored] = read(out / "bench.json")["runs"]
    return scored


def contradictions_in(out: Path) -> list[dict[str, Any]]:
    return [fault for fault in answer_key(out) if fault["type"] == "blended_contradiction"]


def test_plants_each_statement_after_its_place_and_lists_it_in_the_answer_key(
    make_wiki: MakeWiki, tmp_path: Path
) -> None:
    wiki = make_wiki(FILES)
    before = tree_hash(wiki)
    out, llm = tmp_path / "out", SentenceLLM(disputed=(LID, HANDLE))

    scored = run(wiki, out, entry(), handle(), llm=llm)

    alpha = next(text for text in map(str, llm.prompts) if LID in text and "<article>" in text)
    assert f"The trays are emptied weekly. {LID}\n" in article_in(alpha) + "\n"
    planted = contradictions_in(out)
    assert [(fault["location"]["path"], fault["planted"]) for fault in planted] == [
        ("wiki/press/alpha.md", LID),
        ("wiki/press/beta.md", HANDLE),
    ]
    assert [(fault["sentence"], fault["original"]) for fault in planted] == [
        (LID, ""),
        (HANDLE, ""),
    ]
    assert planted[1]["location"]["line"] == 5
    assert scored["scores"]["blended_contradiction"] == {
        "planted": 2,
        "caught": 2,
        "recall": 1.0,
        "matching_findings": 2,
        "false_alarms": 0,
        "precision": 1.0,
        "caught_by": {"blended_contradiction": 2},
        "missed": [],
    }
    assert tree_hash(wiki) == before


def test_no_other_fault_changes_the_sentence_a_statement_follows(
    make_wiki: MakeWiki, tmp_path: Path
) -> None:
    for seed in range(8):
        out = tmp_path / str(seed)

        run(make_wiki(FILES) if not seed else tmp_path / "my-wiki", out, handle(), seeds=(seed,))

        assert not any(
            fault["type"] != "blended_contradiction" and "waterproof" in fault["sentence"]
            for fault in answer_key(out)
        )


def test_several_seeds_plant_each_statement_once(make_wiki: MakeWiki, tmp_path: Path) -> None:
    """In the same copy whatever the order of the seeds, so that `compare` finds the same faults."""
    out = tmp_path / "out"

    scored = run(make_wiki(FILES), out, entry(), handle(), seeds=(8, 7, 9))

    planted = contradictions_in(out)
    assert sorted(fault["planted"] for fault in planted) == sorted([LID, HANDLE])
    assert {fault["seed"] for fault in planted} == {7}
    assert scored["scores"]["blended_contradiction"]["planted"] == 2
    assert scored["scores"]["blended_contradiction"]["caught"] == 2
    assert scored["scores"]["invented_claim"]["planted"] == 3


def test_without_a_file_contradictions_have_no_score_even_with_a_false_alarm(
    make_wiki: MakeWiki, tmp_path: Path
) -> None:
    """Raw Source two contradicts a sentence of the Wiki itself; its Disputed blocks stay."""
    out = tmp_path / "out"

    scored = run(
        make_wiki(FILES), out, llm=SentenceLLM(disputed=("The trays are", "The lid is painted"))
    )

    assert contradictions_in(out) == []
    assert scored["clean"]["false_alarms"] == {"blended_contradiction": 1}
    score = scored["scores"]["blended_contradiction"]
    assert (score["planted"], score["recall"], score["precision"]) == (0, None, None)


def test_deleting_a_disputed_block_is_not_a_fault(make_wiki: MakeWiki, tmp_path: Path) -> None:
    """The statement under the block is left out of planting, so nothing can be planted."""
    wiki = make_wiki(
        {
            "wiki/a.md": "# A\n\n> Raw: [o](../raw/o.md); [p](../raw/p.md)\n\nThe lid is green.\n\n"
            "> **Status: Disputed**\n> Two says grey.\n",
            "raw/o.md": "# O\n\nA green lid.\n",
            "raw/p.md": "# P\n\nA grey lid.\n",
        }
    )

    with pytest.raises(CheckError, match="nowhere to plant"):
        run(wiki, tmp_path / "out")


@pytest.mark.parametrize(
    ("claims", "lost_at"),
    [
        ([], "no_claim"),
        ([(HANDLE, HANDLE)], "judge_accepted"),
        ([("The press's handle: its handle is cut from oak", HANDLE)], "judge_accepted"),
        # Nothing shows which part of the statement the Raw Sources disagree on.
        ([("The handle is cut.", HANDLE)], "unclear"),
        ([("Its handle is not cut from oak.", HANDLE)], "unclear"),
    ],
)
def test_tells_where_a_missed_contradiction_was_lost(
    make_wiki: MakeWiki, tmp_path: Path, claims: list[tuple[str, str]], lost_at: str
) -> None:
    llm = SentenceLLM(disputed=(), extracted={HANDLE: claims})

    scored = run(make_wiki(FILES), tmp_path / "out", handle(), llm=llm)

    [outcome] = [
        each for each in scored["faults"] if each["fault"]["type"] == "blended_contradiction"
    ]
    assert (outcome["caught_by"], outcome["lost_at"]) == ([], lost_at)


def test_a_baseline_cannot_report_a_contradiction(make_wiki: MakeWiki, tmp_path: Path) -> None:
    """Its low score on the statement is neither a catch nor a false alarm."""
    scored = run(make_wiki(FILES), tmp_path / "out", handle(), baseline=FakeBaseline(low=(HANDLE,)))

    scores = scored["baseline"]["scores"]
    assert "blended_contradiction" not in scores
    assert {score["false_alarms"] for score in scores.values()} == {0}


@pytest.mark.parametrize("verifier", [None, "claude-opus-5-5", "Human"])
def test_bench_refuses_an_entry_a_human_did_not_verify(
    make_wiki: MakeWiki, tmp_path: Path, verifier: str | None
) -> None:
    llm = FakeLLM()

    with pytest.raises(CheckError, match=r"contradictions\[1\].*verified_by"):
        run(make_wiki(FILES), tmp_path / "out", entry(), handle(verified_by=verifier), llm=llm)

    assert llm.calls == 0
    assert not (tmp_path / "out").exists()


def command(wiki: Path, out: Path, *options: str) -> tuple[int, FakeLLM]:
    llm = SentenceLLM(disputed=(LID, HANDLE))
    status = main(
        ["bench", str(wiki), "-o", str(out), "--yes", "--faults-per-type", "1", *options],
        make_providers=lambda _: providers_with(llm),
        make_baseline=lambda _: None,
    )
    return status, llm


def test_command_refuses_an_invalid_file_before_any_llm_call(
    make_wiki: MakeWiki, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    fabricated = entry(supported_by={"raw_source": "raw/press/one.md", "quote": "Made up."})
    file = write(tmp_path / "contradictions.json", fabricated)

    status, llm = command(make_wiki(FILES), tmp_path / "out", "--contradictions", str(file))

    assert status == 2
    assert "not verbatim in raw/press/one.md" in capsys.readouterr().err
    assert llm.calls == 0


def test_command_plants_the_whole_file_whatever_the_number_per_type(
    make_wiki: MakeWiki, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    file = write(tmp_path / "contradictions.json", entry(), handle())

    status, _ = command(make_wiki(FILES), tmp_path / "out", "--contradictions", str(file))

    printed = capsys.readouterr()
    assert status == 0
    assert re.search(r"^ *blended contradiction +2 +2 +100% +100%$", printed.out, re.M)
    assert "room for fewer" not in printed.err


def test_command_shows_no_number_for_contradictions_without_a_file(
    make_wiki: MakeWiki, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    status, _ = command(make_wiki(FILES), tmp_path / "out")

    printed = capsys.readouterr()
    assert status == 0
    assert re.search(r"^ *blended contradiction +n/a +n/a +n/a +n/a$", printed.out, re.M)
    assert "blended contradiction" not in printed.err
