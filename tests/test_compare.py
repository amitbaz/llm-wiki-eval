"""`compare` through the command line, on the `bench.json` files of two Benchmarks."""

import json
import re
from itertools import count
from pathlib import Path
from typing import Any

import pytest
from conftest import MakeWiki
from fakes import providers_with
from test_bench import FILES, SentenceLLM
from test_contradictions import HANDLE, LID, entry, handle, write

from llm_wiki_eval.cli import bench, main

Outcomes = dict[str, str]
"""Article -> what became of each of its faults: `x` for caught, `.` for missed."""


def results(
    path: Path,
    outcomes: Outcomes,
    *,
    false_alarms: int = 0,
    retrieval: tuple[str, ...] = ("hybrid",),
    seeds: tuple[int, ...] = (7,),
    faults_per_type: int = 10,
) -> Path:
    """Writes a `bench.json` whose invented claims were caught as told."""
    ids = count()
    faults = [
        {
            "fault": {
                "id": next(ids),
                "seed": seeds[0],
                "type": "invented_claim",
                "location": {"path": article, "line": 3 + number},
                "span": [100 * number, 100 * number + 20],
                "original": "",
                "planted": f"Invented {number}.",
                "sentence": f"Invented {number}.",
            },
            "caught_by": ["unsupported_claim"] if outcome == "x" else [],
            "lost_at": None if outcome == "x" else "no_claim",
        }
        for article, marks in outcomes.items()
        for number, outcome in enumerate(marks)
    ]
    usage = {
        "llm_calls": 0,
        "input_tokens": 0,
        "output_tokens": 0,
        "cost_usd": None,
        "duration_seconds": 0,
        "claims": 100,
    }
    clean = {
        "false_alarms": {"unsupported_claim": false_alarms} if false_alarms else {},
        "claims": 100,
        "flagged_claims": false_alarms,
        "false_alarm_rate": false_alarms / 100,
    }
    document = {
        "schema_version": 2,
        "wiki": "my-wiki",
        "model": "fake",
        "seeds": seeds,
        "faults_per_type": faults_per_type,
        "runs": [
            {"retrieval": mode, "scores": {}, "faults": faults, "clean": clean, "usage": usage}
            for mode in retrieval
        ],
    }
    path.write_text(json.dumps(document), encoding="utf-8")
    return path


def compare(capsys: pytest.CaptureFixture[str], before: Path, after: Path) -> str:
    """What `compare` prints, with each run of spaces made one."""
    assert main(["compare", str(before), str(after)]) == 0
    return re.sub(r" +", " ", capsys.readouterr().out)


def refusal(capsys: pytest.CaptureFixture[str], before: Path, after: Path) -> str:
    assert main(["compare", str(before), str(after)]) == 2
    captured = capsys.readouterr()
    assert captured.out == ""
    return captured.err


def test_shows_what_a_change_gained_between_two_benchmarks(
    make_wiki: MakeWiki,
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    wiki = make_wiki(FILES)
    # Only the second version notices that the Raw Sources disagree.
    file = write(tmp_path / "contradictions.json", entry(), handle())
    for name, disputed in (("before", ()), ("after", (LID, HANDLE))):
        bench(
            wiki,
            providers=providers_with(SentenceLLM(disputed=disputed)),
            output_dir=tmp_path / name,
            contradictions_file=file,
            seeds=(7,),
            faults_per_type=2,
        )
    document: dict[str, Any] = json.loads((tmp_path / "after/bench.json").read_text("utf-8"))
    contradictions = [
        each["fault"]
        for each in document["runs"][0]["faults"]
        if each["fault"]["type"] == "blended_contradiction"
    ]

    shown = compare(capsys, tmp_path / "before/bench.json", tmp_path / "after/bench.json")

    assert "Faults gained: 2" in shown
    assert "Faults lost: none" in shown
    for fault in contradictions:
        place = f"{fault['location']['path']}:{fault['location']['line']}"
        assert f"{place} blended contradiction, seed 7: {fault['sentence']}" in shown
    assert "blended contradiction 2 0 2 +2" in shown


def test_a_gain_in_enough_articles_is_larger_than_chance(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    articles = [f"wiki/{name}.md" for name in "abcdef"]
    before = results(tmp_path / "before.json", dict.fromkeys(articles, "x."), false_alarms=4)
    after = results(tmp_path / "after.json", dict.fromkeys(articles, "xx"), false_alarms=1)

    shown = compare(capsys, before, after)

    assert "Overall recall: 6 of 12 (50%) before, 12 of 12 (100%) after, net +6 faults" in shown
    # Of the 64 ways the six changes can point, two are this extreme: all up and all down.
    assert "p = 0.0312 " in shown
    assert "The difference is larger than chance (p <= 0.05): the after version" in shown
    assert "wiki/c.md 2 1 2 +1" in shown
    assert "Before: 4 of 100 Claims flagged (4%); false alarms: 4 unsupported claim" in shown
    assert "After: 1 of 100 Claims flagged (1%); false alarms: 1 unsupported claim" in shown
    assert "the before version catches more" in compare(capsys, after, before)


def test_the_article_counts_as_one_unit_however_many_faults_it_gained(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    before = results(tmp_path / "before.json", {"wiki/a.md": "." * 20, "wiki/b.md": "x"})
    after = results(tmp_path / "after.json", {"wiki/a.md": "x" * 20, "wiki/b.md": "x"})

    shown = compare(capsys, before, after)

    assert "p = 1.0000 " in shown
    assert "The difference is not larger than chance (p > 0.05)" in shown
    assert "Only 1 Article changed. No difference can pass this test with fewer than 6." in shown


def test_shows_gains_and_losses_and_gives_the_same_p_value_every_time(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    before = results(
        tmp_path / "before.json",
        {"wiki/a.md": "..", "wiki/b.md": ".", "wiki/c.md": ".", "wiki/d.md": "x", "wiki/e.md": "x"},
    )
    after = results(
        tmp_path / "after.json",
        {"wiki/a.md": "xx", "wiki/b.md": "x", "wiki/c.md": "x", "wiki/d.md": ".", "wiki/e.md": "x"},
    )

    shown = compare(capsys, before, after)

    assert "Faults gained: 4" in shown
    assert "Faults lost: 1\n wiki/d.md:3 invented claim, seed 7: Invented 0." in shown
    assert "wiki/d.md 1 1 0 -1" in shown
    assert "wiki/e.md 1 1 1 0" in shown
    # The changes are 2, 1, 1 and 1 apart from their directions: 8 of the 16 totals are 3 or more
    # from zero.
    assert "p = 0.5000 " in shown
    assert compare(capsys, before, after) == shown


def test_no_difference_is_not_larger_than_chance(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    same = {"wiki/a.md": "x.", "wiki/b.md": "x"}

    shown = compare(
        capsys, results(tmp_path / "one.json", same), results(tmp_path / "two.json", same)
    )

    assert "net 0 faults" in shown
    assert "Faults gained: none" in shown
    assert "Faults lost: none" in shown
    assert "p = 1.0000 " in shown
    assert "not larger than chance" in shown


def test_compares_each_retrieval_mode_both_results_have(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    caught = {"wiki/a.md": "x"}
    both = results(tmp_path / "both.json", caught, retrieval=("hybrid", "full_context"))
    hybrid = results(tmp_path / "hybrid.json", caught)
    full = results(tmp_path / "full.json", caught, retrieval=("full_context",))

    assert re.findall("Retrieval: .*", compare(capsys, both, both)) == [
        "Retrieval: hybrid",
        "Retrieval: full context",
    ]
    assert re.findall("Retrieval: .*", compare(capsys, both, full)) == ["Retrieval: full context"]
    assert "Retrieval: hybrid -> full context" in compare(capsys, hybrid, full)


def test_the_order_of_the_seeds_does_not_matter(
    make_wiki: MakeWiki, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    wiki = make_wiki(FILES)
    for name, seeds in (("one", (7, 8)), ("two", (8, 7))):
        bench(
            wiki,
            providers=providers_with(SentenceLLM()),
            output_dir=tmp_path / name,
            seeds=seeds,
            faults_per_type=2,
        )

    shown = compare(capsys, tmp_path / "one/bench.json", tmp_path / "two/bench.json")

    assert "net 0 faults" in shown


def test_refuses_results_with_different_planted_faults(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    before = results(tmp_path / "before.json", {"wiki/a.md": "x."})

    other_seed = results(tmp_path / "seed.json", {"wiki/a.md": "x."}, seeds=(8,))
    assert "the seeds are 7 before and 8 after" in refusal(capsys, before, other_seed)

    more = results(tmp_path / "more.json", {"wiki/a.md": "x.."}, faults_per_type=20)
    assert "--faults-per-type is 10 before and 20 after" in refusal(capsys, before, more)

    other_wiki = results(tmp_path / "wiki.json", {"wiki/b.md": "x."})
    message = refusal(capsys, before, other_wiki)
    assert "different Planted Faults" in message
    assert "the Wiki, the contradictions file or the way faults are planted has changed" in message
    assert "(2 faults only before, 2 only after)" in message


def test_refuses_files_it_cannot_compare(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    good = results(tmp_path / "good.json", {"wiki/a.md": "x"})

    def refused(content: str) -> str:
        path = tmp_path / "bad.json"
        path.write_text(content, encoding="utf-8")
        return refusal(capsys, path, good)

    old = refused('{"schema_version": 1, "runs": []}')
    assert "bad.json has schema_version 1, and compare reads only 2 and 3. Run bench again" in old
    assert "is not a bench.json" in refused('{"schema_version": 8, "findings": []}')
    assert "is not valid JSON" in refused("# Report")
    assert "is not a valid bench.json: " in refused('{"schema_version": 2, "runs": [{}]}')
    assert "no retrieval mode in common" in refused(
        good.read_text("utf-8").replace('"runs": [', '"runs": [], "ignored": [')
    )
    assert "no Planted Faults to compare" in refusal(
        capsys, results(tmp_path / "none.json", {}), results(tmp_path / "none.json", {})
    )
    assert "No such file" in refusal(capsys, tmp_path / "missing.json", good)


RECORDED = Path(__file__).parents[1] / "docs" / "results"


@pytest.mark.parametrize(
    ("before", "after"),
    [
        ("baseline/sample-1", "baseline/sample-2"),
        ("baseline/sample-1", "new-extraction/sample-haiku"),
        ("baseline/sample-1", "new-extraction/sample-sonnet"),
        ("baseline/held-out-1", "new-extraction/held-out-haiku"),
        ("new-extraction/sample-haiku-fixed", "extraction-fixes/sample-haiku"),
    ],
)
def test_compares_results_recorded_before_they_named_their_version(
    capsys: pytest.CaptureFixture[str], before: str, after: str
) -> None:
    files = [RECORDED / folder / "bench.json" for folder in (before, after)]
    assert all("produced_by" not in json.loads(file.read_text("utf-8")) for file in files)

    assert "Overall recall: " in compare(capsys, *files)


def test_compares_an_older_result_with_a_new_one(
    make_wiki: MakeWiki, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    new = tmp_path / "out" / "bench.json"
    bench(
        make_wiki(FILES),
        providers=providers_with(SentenceLLM()),
        output_dir=new.parent,
        seeds=(7,),
        faults_per_type=2,
    )
    document = json.loads(new.read_text("utf-8"))
    del document["produced_by"]
    old = tmp_path / "old.json"
    old.write_text(json.dumps({**document, "schema_version": 2}), encoding="utf-8")

    assert "net 0 faults" in compare(capsys, old, new)


def test_says_why_the_oldest_recorded_result_cannot_be_compared(
    capsys: pytest.CaptureFixture[str],
) -> None:
    oldest = RECORDED / "bench-6-articles" / "bench.json"

    assert "has schema_version 1, and compare reads only 2 and 3" in refusal(capsys, oldest, oldest)


def test_compares_results_with_labels_recorded_before_they_were_counted_by_kind(
    capsys: pytest.CaptureFixture[str],
) -> None:
    files = [
        RECORDED / folder / "bench.json" for folder in ("baseline/sample-1", "baseline/sample-2")
    ]
    recorded = [json.loads(file.read_text("utf-8")) for file in files]
    assert all(each["labels"] and "label_counts" not in each for each in recorded)

    assert "Overall recall: " in compare(capsys, *files)
