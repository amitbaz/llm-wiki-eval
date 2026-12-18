"""The judge's Verdict compared with Labeled Claims, by `labels judge` and `bench --labels`."""

import json
from collections.abc import Callable
from pathlib import Path
from typing import Any

import anthropic
import pytest
from conftest import MakeWiki, recorded_run, tree_hash
from fakes import CONTRADICTED, NOT_FOUND, FakeLLM, providers_with
from test_labels import with_pools

from llm_wiki_eval.cli import main
from llm_wiki_eval.cli.providers import ProviderError
from llm_wiki_eval.core import NotJudgedReason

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
        spot_check: dict[str, Any] | None = None,
    ) -> int:
        document: dict[str, Any] = {"schema_version": 1, "labels": labels}
        if spot_check is not None:
            document |= {"schema_version": 2, "spot_check": spot_check}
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


ALL_LABELS = (SUPPORTED_LABEL, CONTRADICTED_LABEL, NOT_FOUND_LABEL, COMPARATIVE_LABEL)
ALL_CALLS = 3 * 2 + 1
"""Each plain Claim against each of the two Raw Sources, the Comparative Claim against both."""


def steam_llm(fail_after: int | None = None) -> FakeLLM:
    """Rightly rejects one Claim, and gives no usable answer on another."""
    return FakeLLM(
        verdicts={(STEAM, ELECTRIC): (CONTRADICTED, "It is electric.")},
        broken={(LID, "# Two"): NotJudgedReason.REFUSED_ANSWER},
        fail_after=fail_after,
        error=ProviderError("connection lost"),
    )


def without_clock_and_cache(results: Any) -> Any:
    """Whether the provider still has a prompt cached depends on when a run resumes."""
    for name in ("duration_seconds", "cache_write_tokens", "cache_read_tokens"):
        del results["labels"]["usage"][name]
    del results["produced_by"]["started_at"]
    return results


@pytest.mark.parametrize("fail_after", range(ALL_CALLS))
def test_an_interrupted_run_resumes_with_the_same_results(
    judge: Run, capsys: pytest.CaptureFixture[str], fail_after: int
) -> None:
    whole = steam_llm()
    assert judge(*ALL_LABELS, llm=whole) == 0
    assert whole.calls == ALL_CALLS
    expected = without_clock_and_cache(judge.results)
    capsys.readouterr()

    assert judge(*ALL_LABELS, llm=steam_llm(fail_after)) == 2
    err = capsys.readouterr().err
    assert "Run the same command again to resume" in err
    assert "interrupted run is saved" not in err
    resumed = steam_llm()
    assert judge(*ALL_LABELS, llm=resumed) == 0

    assert "interrupted run is saved" in capsys.readouterr().err
    assert without_clock_and_cache(judge.results) == expected
    # At most the first of the two calls for each of the three plain Claims is made again.
    assert fail_after + resumed.calls <= ALL_CALLS + 3


def test_a_finished_run_is_not_reused(judge: Run, capsys: pytest.CaptureFixture[str]) -> None:
    judge(*ALL_LABELS, llm=steam_llm(3))
    judge(*ALL_LABELS, llm=steam_llm())
    capsys.readouterr()
    again = steam_llm()

    judge(*ALL_LABELS, llm=again)

    assert again.calls == ALL_CALLS
    assert "interrupted run is saved" not in capsys.readouterr().err


@pytest.mark.parametrize("changed", ["labels", "model", "article", "raw source", "output"])
def test_does_not_resume_from_other_work(judge: Run, changed: str) -> None:
    judge(*ALL_LABELS, llm=steam_llm(3))
    labels = ALL_LABELS
    llm = steam_llm()
    if changed == "labels":
        labels = (*ALL_LABELS[:3], COMPARATIVE_LABEL | {"reason": "Read again."})
    elif changed == "model":
        llm.name = "other"
    elif changed == "output":
        judge.out = judge.out.with_name("other")
    else:
        # Both files end in a paragraph the judge is shown.
        path = judge.wiki / ("wiki/press.md" if changed == "article" else TWO)
        path.write_text(path.read_text("utf-8") + "It is loud.\n", "utf-8")

    judge(*labels, llm=llm)

    assert llm.calls == ALL_CALLS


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


def test_the_wrong_kind_of_failure_is_caught_but_shown_separately(
    judge: Run, capsys: pytest.CaptureFixture[str]
) -> None:
    llm = FakeLLM(
        verdicts={
            (STEAM, "motor"): (NOT_FOUND, "Steam is not mentioned."),
            (LID, "# One"): (CONTRADICTED, "The lid is red."),
            (LID, "# Two"): (NOT_FOUND, "No lid."),
        }
    )

    judge(SUPPORTED_LABEL, CONTRADICTED_LABEL, NOT_FOUND_LABEL, llm=llm)

    labels = judge.results["labels"]
    assert labels["unsupported_caught"] == 2
    assert labels["contradicted_as_not_found"] == 1
    assert labels["not_found_as_contradicted"] == 1
    assert (
        "Caught as the wrong kind: 1 Contradicted judged Not Found, "
        "1 Not Found judged Contradicted" in capsys.readouterr().out
    )


def test_each_disagreement_gives_both_verdicts_the_reason_and_the_source_text(
    judge: Run, capsys: pytest.CaptureFixture[str]
) -> None:
    llm = FakeLLM(
        verdicts={
            (WEIGHT, "# One"): (CONTRADICTED, "It says another weight."),
            (WEIGHT, "# Two"): (NOT_FOUND, "No weight is given."),
            (STEAM, "motor"): (CONTRADICTED, "The motor is electric."),
        }
    )

    judge(SUPPORTED_LABEL, CONTRADICTED_LABEL, llm=llm)

    labels = judge.results["labels"]
    [found] = labels["disagreements"]
    assert found["claim"]["text"] == WEIGHT
    assert found["claim"]["location"] == {"path": "wiki/press.md", "line": 5}
    assert (found["expected"], found["judged"]) == ("supported", "contradicted")
    assert [each["reason"] for each in found["verdicts"]] == [
        "It says another weight.",
        "No weight is given.",
    ]
    assert labels["raw_sources"] == {ONE: FILES[ONE], TWO: FILES[TWO]}
    for text in (
        WEIGHT,
        "Label: **Supported**",
        "Judge: **Contradicted**",
        "It says another weight.",
        "No weight is given.",
        f"A human read it: {WEIGHT}",
        FILES[ONE],
        FILES[TWO],
    ):
        assert text in judge.report
    assert STEAM not in judge.report
    printed = capsys.readouterr().out
    assert "Disagreements: 1" in printed
    assert str(judge.out / "judge-results.md") in printed


def test_a_source_holding_a_code_fence_stays_one_block_in_the_report(
    make_wiki: MakeWiki, tmp_path: Path
) -> None:
    fenced = "# One\n\n````md\n# Not a heading\n````\n"
    run = Run(make_wiki, tmp_path)
    (run.wiki / ONE).write_text(fenced, encoding="utf-8")

    run(NOT_FOUND_LABEL, llm=FakeLLM())

    assert f"`````\n{fenced}`````" in run.report


def test_a_labeled_comparative_claim_is_judged_against_all_its_sources_together(
    judge: Run,
) -> None:
    llm = FakeLLM(verdicts={(SAME, "<source path"): (NOT_FOUND, "Nothing compares them.")})

    judge(COMPARATIVE_LABEL, llm=llm)

    [prompt] = llm.prompts
    assert FILES[ONE] in prompt
    assert FILES[TWO] in prompt
    [found] = judge.results["labels"]["disagreements"]
    assert found["joint_verdict"] == {
        "raw_sources": [ONE, TWO],
        "verdict": "not_found",
        "reason": "Nothing compares them.",
    }
    assert "Nothing compares them." in judge.report


def test_a_label_whose_judging_got_a_broken_answer_is_neither_caught_nor_passed(
    judge: Run, capsys: pytest.CaptureFixture[str]
) -> None:
    llm = FakeLLM(
        verdicts={(STEAM, "motor"): (CONTRADICTED, "It is electric.")},
        broken={
            (SAME, "<source path"): NotJudgedReason.UNREADABLE_ANSWER,
            (WEIGHT, "# Two"): NotJudgedReason.REFUSED_ANSWER,
            (LID, "# One"): NotJudgedReason.CUT_OFF_ANSWER,
        },
    )

    status = judge(SUPPORTED_LABEL, CONTRADICTED_LABEL, NOT_FOUND_LABEL, COMPARATIVE_LABEL, llm=llm)

    assert status == 0
    labels = judge.results["labels"]
    assert (labels["claims"], labels["unjudged_claims"]) == (4, 3)
    assert (labels["unsupported_caught"], labels["unsupported"]) == (1, 1)
    assert (labels["supported_passed"], labels["supported"]) == (0, 0)
    assert labels["passed_share"] is None
    assert labels["disagreements"] == []
    assert [(each["claim"]["text"], each["reason"]) for each in labels["claims_not_judged"]] == [
        (WEIGHT, "refused_answer"),
        (LID, "cut_off_answer"),
        (SAME, "unreadable_answer"),
    ]
    assert f"- `wiki/press.md` (line 5): {LID}\n  - The LLM's answer was cut off." in judge.report
    assert "Not judged, and left out of these counts: 3" in capsys.readouterr().out


def test_an_error_that_every_call_would_get_still_stops_it(
    judge: Run, capsys: pytest.CaptureFixture[str]
) -> None:
    llm = FakeLLM(fail_after=1, error=anthropic.AnthropicError("connection lost"))

    assert judge(SUPPORTED_LABEL, NOT_FOUND_LABEL, llm=llm) == 2
    assert "connection lost" in capsys.readouterr().err
    assert not judge.out.exists()


def test_only_the_judge_is_asked_and_the_wiki_is_left_unchanged(judge: Run) -> None:
    before = tree_hash(judge.wiki)
    llm = FakeLLM()

    judge(SUPPORTED_LABEL, NOT_FOUND_LABEL, COMPARATIVE_LABEL, llm=llm)

    assert llm.calls == 5  # Two Claims against each of two Raw Sources, and one comparison.
    assert judge.results["labels"]["usage"]["llm_calls"] == 5
    assert tree_hash(judge.wiki) == before


def test_labels_that_share_sources_are_judged_one_after_another_and_cached(
    judge: Run, capsys: pytest.CaptureFixture[str]
) -> None:
    llm = FakeLLM()
    second_comparison = label(STEAM, "contradicted", (ONE, ELECTRIC), comparative=True)

    labels = (COMPARATIVE_LABEL, SUPPORTED_LABEL, second_comparison, NOT_FOUND_LABEL)
    judge(*labels, llm=llm, options=("--yes", "--concurrency", "1"))

    first, second, *plain = llm.prompts
    assert (SAME in first, STEAM in second) == (True, True)
    assert all("<source path" not in prompt for prompt in plain)
    # Each Raw Source alone, and both together, are written once and read once.
    assert [call.cache_read_tokens > 0 for call in llm.calls_made] == [
        *(False, True),
        *(False, False, True, True),
    ]
    results = judge.results["labels"]
    assert results["usage"]["cache_read_tokens"] > 0
    # Reported in the order of the labels file, with the Verdicts of the right Claims.
    assert [found["claim"]["text"] for found in results["disagreements"]] == [STEAM, LID]
    assert "of it cached" in capsys.readouterr().out.split("Labeled Claims")[1]


@pytest.mark.parametrize(("options", "status"), [((), 1), (("--dry-run",), 0)])
def test_shows_an_estimate_and_judges_nothing_unless_confirmed(
    judge: Run, capsys: pytest.CaptureFixture[str], options: tuple[str, ...], status: int
) -> None:
    llm = FakeLLM()

    assert judge(SUPPORTED_LABEL, COMPARATIVE_LABEL, llm=llm, options=options) == status

    printed = capsys.readouterr().out
    assert "Labeled Claims: 2" in printed
    assert "LLM calls:      3 " in printed
    assert "Cost:" in printed
    assert "guessed" not in printed
    assert llm.calls == 0
    assert not judge.out.exists()


def test_judges_once_the_estimate_is_confirmed(judge: Run) -> None:
    assert judge(SUPPORTED_LABEL, llm=FakeLLM(), options=(), answer=True) == 0
    assert judge.results["labels"]["claims"] == 1


def test_refuses_labels_a_human_did_not_verify(
    judge: Run, capsys: pytest.CaptureFixture[str]
) -> None:
    llm = FakeLLM()

    status = judge(SUPPORTED_LABEL, NOT_FOUND_LABEL | {"verified_by": None}, llm=llm)

    captured = capsys.readouterr()
    assert status == 2
    assert "labels[1] not verified by a human" in captured.err
    assert "Estimate" not in captured.out
    assert llm.calls == 0
    assert not judge.out.exists()


def test_refuses_a_label_whose_article_links_to_nothing_to_judge_against(
    judge: Run, capsys: pytest.CaptureFixture[str]
) -> None:
    (judge.wiki / "wiki/press.md").write_text(f"# Press\n\n{LID}\n", encoding="utf-8")
    llm = FakeLLM()

    assert judge(NOT_FOUND_LABEL, llm=llm) == 2
    assert "wiki/press.md links to no Raw Source" in capsys.readouterr().err
    assert llm.calls == 0


def test_bench_compares_the_judge_with_the_labels(
    make_wiki: MakeWiki, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    labels = tmp_path / "labels.json"
    given = [SUPPORTED_LABEL, CONTRADICTED_LABEL]
    labels.write_text(json.dumps({"schema_version": 1, "labels": given}), encoding="utf-8")
    out = tmp_path / "out"

    with recorded_run() as run:
        status = main(
            ["bench", str(make_wiki(FILES)), "-o", str(out), "--labels", str(labels), "--yes"],
            make_providers=lambda _: providers_with(FakeLLM()),
            make_baseline=lambda _: None,
        )

    assert status == 0
    results = json.loads((out / "bench.json").read_text("utf-8"))
    run.is_in(results, (out / "judge-results.md").read_text("utf-8"))
    scored = results["labels"]
    assert (scored["unsupported_caught"], scored["unsupported"]) == (0, 1)
    assert (scored["supported_passed"], scored["supported"]) == (1, 1)
    assert scored["usage"]["llm_calls"] == 4
    assert STEAM in (out / "judge-results.md").read_text("utf-8")
    printed = capsys.readouterr().out
    assert "include judging the labels" in printed
    assert "2 human-verified labels: 1 supported, 1 contradicted" in printed
    assert "Unsupported Claims caught: 0 of 1 (0%)" in printed
    assert "Disagreements: 1" in printed


def test_results_say_which_version_wrote_them_and_when(judge: Run) -> None:
    with recorded_run() as run:
        judge(SUPPORTED_LABEL, llm=FakeLLM())

    assert judge.results["schema_version"] == 2
    run.is_in(judge.results, judge.report)


def agent_labels(*, rejected: int = 1) -> tuple[tuple[dict[str, Any], ...], dict[str, Any]]:
    """A file an agent labelled: 22 sure labels, of which a person approved the 20 sampled ones
    after rejecting `rejected` of them, and one unsure label a person approved."""
    sure = tuple(
        label(f"{WEIGHT} ({number})", "supported", (ONE, WEIGHT), article_quote=WEIGHT)
        | ({} if number < 20 else {"verified_by": None})
        for number in range(22)
    )
    unsure = CONTRADICTED_LABEL | {"unsure": "The guides may describe another press."}
    labels = (*sure, unsure)
    rounds = with_pools(labels, [{"sampled": list(range(20)), "rejected": rejected}])
    return labels, {"seed": 7, "rounds": rounds}


def test_accepts_agent_labels_whose_spot_check_passed_and_counts_them_apart(
    judge: Run, capsys: pytest.CaptureFixture[str]
) -> None:
    labels, spot_check = agent_labels()

    assert judge(*labels, llm=FakeLLM(), spot_check=spot_check) == 0

    assert judge.results["label_counts"] == {
        "labeled_claims": 21,
        "agent_labels": 2,
        "spot_check_sampled": 20,
        "spot_check_rejected": 1,
    }
    assert judge.results["labels"]["claims"] == 23
    printed = capsys.readouterr().out
    assert "23 labels: 21 Labeled Claims, 2 Agent Labels" in printed
    assert "Agent Labels, not checked by a person: a person rejected 1 of 20 sampled" in printed
    report = judge.report
    assert "21 Labeled Claims, verified by a person, and 2 Agent Labels" in report
    assert "Agent Labels, not checked by a person: a person rejected 1 of 20 sampled" in report


def test_disagreements_say_which_labels_are_agent_labels(
    judge: Run, capsys: pytest.CaptureFixture[str]
) -> None:
    labels, spot_check = agent_labels()
    agent, person = f"{WEIGHT} (21)", f"{WEIGHT} (5)"
    llm = FakeLLM(
        verdicts={
            (agent, ""): (CONTRADICTED, "It says another weight."),
            (person, ""): (CONTRADICTED, "It says another weight."),
            (STEAM, ""): (CONTRADICTED, "It is electric."),
        }
    )

    assert judge(*labels, llm=llm, spot_check=spot_check) == 0

    disagreements = judge.results["labels"]["disagreements"]
    assert {each["claim"]["text"]: each["agent_label"] for each in disagreements} == {
        person: False,
        agent: True,
    }
    sections = {each.split("\n", 1)[0]: each for each in judge.report.split("#### ")}
    (by_agent,) = (text for title, text in sections.items() if title.endswith(agent))
    (by_person,) = (text for title, text in sections.items() if title.endswith(person))
    assert "Label: **Supported**, an Agent Label, not checked by a person." in by_agent
    assert "Agent Label" not in by_person
    printed = capsys.readouterr()
    assert "Labeled Claims: 21\n  Agent Labels:   2\n" in printed.out
    assert "Judging the Labeled Claims and Agent Labels" in printed.err


def unsure_not_verified() -> tuple[tuple[dict[str, Any], ...], dict[str, Any]]:
    *sure, unsure = agent_labels()[0]
    return (*sure, unsure | {"verified_by": None}), agent_labels()[1]


@pytest.mark.parametrize(
    ("file", "reason"),
    [
        (
            lambda: (agent_labels()[0], {"seed": 7}),
            "its spot check has not passed: no round sampled yet",
        ),
        (unsure_not_verified, "labels[22] is unsure and not verified by a human"),
        (
            lambda: agent_labels(rejected=3),
            "round 1 rejected 3 of 20, more than 2: sample another round",
        ),
        (
            lambda: (
                tuple(
                    each | ({"verified_by": None} if number == 3 else {})
                    for number, each in enumerate(agent_labels()[0])
                ),
                agent_labels()[1],
            ),
            "labels[3] was rejected in round 1 and not yet approved by a human",
        ),
    ],
    ids=["no round", "unsure label unchecked", "failed", "rejected label unchecked"],
)
def test_refuses_agent_labels_whose_spot_check_has_not_passed(
    judge: Run,
    capsys: pytest.CaptureFixture[str],
    file: Callable[[], tuple[tuple[dict[str, Any], ...], dict[str, Any]]],
    reason: str,
) -> None:
    labels, spot_check = file()
    llm = FakeLLM()

    assert judge(*labels, llm=llm, spot_check=spot_check) == 2

    assert reason in capsys.readouterr().err
    assert llm.calls == 0
    assert not judge.out.exists()


def test_bench_accepts_agent_labels_whose_spot_check_passed_and_counts_them_apart(
    make_wiki: MakeWiki, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    labels, spot_check = agent_labels()
    file = tmp_path / "labels.json"
    document = {"schema_version": 2, "labels": labels, "spot_check": spot_check}
    file.write_text(json.dumps(document), encoding="utf-8")
    out = tmp_path / "out"

    status = main(
        ["bench", str(make_wiki(FILES)), "-o", str(out), "--labels", str(file), "--yes"],
        make_providers=lambda _: providers_with(FakeLLM()),
        make_baseline=lambda _: None,
    )

    assert status == 0
    results = json.loads((out / "bench.json").read_text("utf-8"))
    assert results["label_counts"] == {
        "labeled_claims": 21,
        "agent_labels": 2,
        "spot_check_sampled": 20,
        "spot_check_rejected": 1,
    }
    report = (out / "judge-results.md").read_text("utf-8")
    assert "21 Labeled Claims, verified by a person, and 2 Agent Labels" in report
    assert "Agent Labels, not checked by a person: a person rejected 1 of 20 sampled" in report
    printed = capsys.readouterr()
    assert "23 labels: 21 Labeled Claims, 2 Agent Labels" in printed.out
    assert "Agent Labels, not checked by a person: a person rejected 1 of 20 sampled" in printed.out
    assert "Judging the Labeled Claims and Agent Labels" in printed.err


def test_bench_refuses_agent_labels_whose_spot_check_failed(
    make_wiki: MakeWiki, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    labels, spot_check = agent_labels(rejected=3)
    file = tmp_path / "labels.json"
    document = {"schema_version": 2, "labels": labels, "spot_check": spot_check}
    file.write_text(json.dumps(document), encoding="utf-8")
    llm = FakeLLM()

    status = main(
        ["bench", str(make_wiki(FILES)), "-o", str(tmp_path / "out"), "--labels", str(file)],
        make_providers=lambda _: providers_with(llm),
        make_baseline=lambda _: None,
    )

    assert status == 2
    assert "round 1 rejected 3 of 20, more than 2" in capsys.readouterr().err
    assert llm.calls == 0


def test_human_verified_labels_are_counted_as_labeled_claims(judge: Run) -> None:
    judge(*ALL_LABELS, llm=FakeLLM())

    assert judge.results["label_counts"] == {
        "labeled_claims": 4,
        "agent_labels": 0,
        "spot_check_sampled": None,
        "spot_check_rejected": None,
    }
    assert "Agent Label" not in judge.report
