"""A cut-off, refused or unreadable LLM answer costs a run one Article or Claim, not the rest."""

import json
from pathlib import Path
from typing import Any

import anthropic
import httpx2
import pytest
from conftest import RAW, MakeWiki
from fakes import NOT_FOUND, FakeLLM, InterruptedRunError, providers_with

from llm_wiki_eval.cli import evaluate, main
from llm_wiki_eval.core import NotJudgedReason

LINKED = "> Raw: [one](../raw/one.md)"
ALPHA = f"# Alpha\n\n{LINKED}\n\nWidgets are blue.\nWidgets are round.\nWidgets are heavy.\n"
BETA = f"# Beta\n\n{LINKED}\n\nGadgets are red.\n"
BLUE, ROUND, HEAVY = "Widgets are blue.", "Widgets are round.", "Widgets are heavy."
RED = "Gadgets are red."
SOURCE = "Collected: 2026-01-02"
"""Found in the Raw Source only, so in the prompts of the judge."""
REWORD = "found nothing that backs up the claim"
"""Found only in the prompt that asks for another search query."""
CUT_OFF, REFUSED, UNREADABLE = (
    NotJudgedReason.CUT_OFF_ANSWER,
    NotJudgedReason.REFUSED_ANSWER,
    NotJudgedReason.UNREADABLE_ANSWER,
)
Broken = dict[tuple[str, ...], NotJudgedReason]


def a_wiki(make_wiki: MakeWiki) -> Path:
    return make_wiki(
        {
            "wiki/alpha.md": ALPHA,
            "wiki/beta.md": BETA,
            "raw/one.md": RAW,
            "raw/other.md": "# Other\n\nWidgets are heavy and round, gadgets red.\n",
        }
    )


def an_llm(broken: Broken, **options: Any) -> FakeLLM:
    return FakeLLM(
        claims={
            "# Alpha": [(claim, claim) for claim in (BLUE, ROUND, HEAVY)],
            "# Beta": [(RED, RED)],
        },
        broken=broken,
        **options,
    )


def run(wiki: Path, out: Path, llm: FakeLLM) -> dict[str, Any]:
    evaluate(wiki, providers=providers_with(llm), output_dir=out)
    return json.loads((out / "findings.json").read_text(encoding="utf-8"))


@pytest.mark.parametrize(
    ("reason", "text"),
    [
        (CUT_OFF, "The LLM's answer was cut off."),
        (REFUSED, "The LLM refused to answer."),
        (UNREADABLE, "The LLM's answer could not be read."),
        (NotJudgedReason.PROMPT_TOO_LONG, "The question was too long for the LLM."),
    ],
)
def test_an_article_whose_extraction_got_a_broken_answer_is_not_judged(
    make_wiki: MakeWiki, tmp_path: Path, reason: NotJudgedReason, text: str
) -> None:
    out = tmp_path / "out"

    document = run(a_wiki(make_wiki), out, an_llm({("# Alpha",): reason}))

    assert document["articles_not_judged"] == [{"path": "wiki/alpha.md", "reason": reason.value}]
    assert [article["path"] for article in document["articles"]] == ["wiki/beta.md"]
    assert document["articles_left_out"] == 0
    assert document["usage"]["llm_calls"] == 3, "the broken answer is paid for too"
    assert f"| wiki/alpha.md | {text} |" in (out / "report.md").read_text(encoding="utf-8")


@pytest.mark.parametrize(
    "question",
    [(ROUND, SOURCE), (ROUND, REWORD), (ROUND, "# Other")],
    ids=["judge", "reword", "search"],
)
def test_a_claim_whose_judging_got_a_broken_answer_is_not_judged(
    make_wiki: MakeWiki, tmp_path: Path, question: tuple[str, ...]
) -> None:
    """Whichever of the questions about it was answered badly."""
    out = tmp_path / "out"
    llm = an_llm({question: REFUSED}, verdicts={(ROUND, SOURCE): (NOT_FOUND, "No shape is given.")})

    document = run(a_wiki(make_wiki), out, llm)

    alpha, beta = document["articles"]
    assert [judged["claim"]["text"] for judged in alpha["claims"]] == [BLUE, HEAVY]
    [unjudged] = alpha["claims_not_judged"]
    assert (unjudged["claim"]["text"], unjudged["reason"]) == (ROUND, "refused_answer")
    assert alpha["faithfulness_score"] == 1.0
    counts = ("supported_claims", "judged_claims", "unjudged_claims")
    assert [alpha[count] for count in counts] == [2, 2, 1]
    assert [beta[count] for count in counts] == [1, 1, 0]
    assert document["findings"] == []
    assert document["usage"]["claims"] == 3
    report = (out / "report.md").read_text(encoding="utf-8")
    assert "| wiki/alpha.md | 100% | 2 | 2 | 1 |" in report
    assert "- Claims not judged: 1" in report
    listed = report.split("## Claims not judged\n")[1].split("\n## ")[0]
    assert f"- `wiki/alpha.md` (line 6): {ROUND}\n  - The LLM refused to answer." in listed


def test_a_comparative_claim_can_be_left_unjudged_too(make_wiki: MakeWiki, tmp_path: Path) -> None:
    both = ALPHA.replace(LINKED, f"{LINKED}; [other](../raw/other.md)")
    wiki = make_wiki({"wiki/alpha.md": both, "raw/one.md": RAW, "raw/other.md": "# Other\n"})
    llm = an_llm({(ROUND, SOURCE, "# Other"): CUT_OFF}, comparative=(ROUND,))

    document = run(wiki, tmp_path / "out", llm)

    [article] = document["articles"]
    assert [each["reason"] for each in article["claims_not_judged"]] == ["cut_off_answer"]


def test_an_article_with_no_judged_claim_has_no_score(make_wiki: MakeWiki, tmp_path: Path) -> None:
    out = tmp_path / "out"

    document = run(a_wiki(make_wiki), out, an_llm({(RED, SOURCE): UNREADABLE}))

    assert document["articles"][1]["faithfulness_score"] is None
    report = (out / "report.md").read_text(encoding="utf-8")
    assert "| wiki/beta.md | n/a (no Claims judged) | 0 | 0 | 1 |" in report


def test_the_command_says_what_was_not_judged(
    make_wiki: MakeWiki, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    llm = an_llm({("# Alpha",): CUT_OFF, (RED, SOURCE): REFUSED})

    status = main(
        [
            *("eval", str(a_wiki(make_wiki)), "-o", str(tmp_path / "out"), "--yes"),
            *("--concurrency", "1"),
        ],
        make_providers=lambda _: providers_with(llm),
    )

    printed = capsys.readouterr()
    assert status == 0
    assert "      Not judged: no usable LLM answer\n" in printed.err
    assert "      0 Claims, 1 not judged, 0 Findings, Faithfulness Score n/a\n" in printed.err
    assert "Not judged: 1 Article, 1 Claim. The report says why.\n" in printed.out


def test_a_resumed_run_does_not_repeat_a_question_that_got_a_broken_answer(
    make_wiki: MakeWiki, tmp_path: Path
) -> None:
    wiki = a_wiki(make_wiki)
    broken: Broken = {("# Beta",): CUT_OFF, (ROUND, SOURCE): REFUSED}
    whole = run(wiki, tmp_path / "whole", an_llm(broken))
    for fail_after in range(1, whole["usage"]["llm_calls"]):
        first, second = an_llm(broken, fail_after=fail_after), an_llm(broken)
        with pytest.raises(InterruptedRunError):
            run(wiki, tmp_path / "resumed", first)

        resumed = run(wiki, tmp_path / "resumed", second)

        assert not set(first.prompts) & set(second.prompts)
        assert without_clock_and_usage(resumed) == without_clock_and_usage(whole)
        assert resumed["usage"]["llm_calls"] == whole["usage"]["llm_calls"]


def without_clock_and_usage(document: dict[str, Any]) -> dict[str, Any]:
    """When a run started, and what it took, which depends on the provider's prompt cache too."""
    version = document["produced_by"]["version"]
    return {**document, "produced_by": version, "usage": None}


def api_error(kind: type[anthropic.APIStatusError], status: int, text: str) -> Exception:
    request = httpx2.Request("POST", "https://api.example.com/v1/messages")
    return kind(text, response=httpx2.Response(status, request=request), body=None)


@pytest.mark.parametrize("fail_after", [0, 2], ids=["extraction", "judging"])
@pytest.mark.parametrize(
    "error",
    [
        api_error(anthropic.AuthenticationError, 401, "invalid x-api-key"),
        api_error(anthropic.BadRequestError, 400, "Your credit balance is too low"),
        anthropic.APIConnectionError(request=httpx2.Request("POST", "https://api.example.com")),
    ],
    ids=["authentication", "credit", "connection"],
)
def test_an_error_that_every_call_would_get_stops_the_run_and_leaves_it_resumable(
    make_wiki: MakeWiki,
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
    error: Exception,
    fail_after: int,
) -> None:
    out = tmp_path / "out"
    command = ["eval", str(a_wiki(make_wiki)), "-o", str(out), "--yes"]
    stopped = an_llm({}, fail_after=fail_after, error=error)

    status = main(command, make_providers=lambda _: providers_with(stopped))

    assert status == 2
    assert "Run the same command again to resume" in capsys.readouterr().err
    assert not out.exists()

    resumed = an_llm({})
    assert main(command, make_providers=lambda _: providers_with(resumed)) == 0
    assert stopped.calls + resumed.calls == 6
