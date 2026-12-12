"""`eval` shows an estimate and asks before it spends on LLM calls."""

import json
from collections.abc import Callable
from pathlib import Path
from typing import Any

import anthropic
import httpx2
import pytest
from conftest import RAW, MakeWiki
from fakes import FakeLLM, providers_with
from pydantic import BaseModel

from llm_wiki_eval.checks import ArticleSelection, Estimate
from llm_wiki_eval.cli import check, evaluate, main
from llm_wiki_eval.cli.providers import PRICES, AnthropicLLM
from llm_wiki_eval.core import BrokenAnswerError, LLMCall, NotJudgedReason
from llm_wiki_eval.judge import JUDGE_PROMPT_CHARS, Judge

LINKED = "# {title}\n\n> Raw: [w](../raw/here.md)\n\nWidgets are blue. Widgets are round.\n"


def two_articles(make_wiki: MakeWiki) -> Path:
    return make_wiki(
        {
            "wiki/alpha.md": LINKED.format(title="Alpha"),
            "wiki/beta.md": LINKED.format(title="Beta"),
            "wiki/unlinked.md": "# Gamma\n\nNo sources.\n",
            "raw/here.md": RAW,
        }
    )


def never_asked(prompt: str) -> bool:
    raise AssertionError(f"asked {prompt!r}")


def answering(answer: bool, asked: list[str]) -> Callable[[str], bool]:
    def ask(prompt: str) -> bool:
        asked.append(prompt)
        return answer

    return ask


def test_dry_run_shows_the_estimate_and_makes_no_llm_call(
    make_wiki: MakeWiki, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    llm = FakeLLM()

    status = main(
        ["eval", str(two_articles(make_wiki)), "-o", str(tmp_path / "out"), "--dry-run"],
        make_providers=lambda _: providers_with(llm),
        ask=never_asked,
    )

    out = capsys.readouterr().out
    assert status == 0
    assert llm.calls == 0
    assert not (tmp_path / "out").exists()
    assert "Articles:  2" in out
    assert "Claims:    about 6" in out
    assert "Cost:      under $0.01" in out
    assert "Duration:  under a minute" in out
    assert "Assumed: 15% of the Claims" in out
    assert "Dry run" in out


def test_asks_before_judging_and_judges_nothing_when_declined(
    make_wiki: MakeWiki, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    llm = FakeLLM()
    asked: list[str] = []

    status = main(
        ["eval", str(two_articles(make_wiki)), "-o", str(tmp_path / "out")],
        make_providers=lambda _: providers_with(llm),
        ask=answering(False, asked),
    )

    assert status == 1
    assert len(asked) == 1
    assert llm.calls == 0
    assert not (tmp_path / "out").exists()
    assert "--yes" in capsys.readouterr().err


def test_judges_once_confirmed(make_wiki: MakeWiki, tmp_path: Path) -> None:
    llm = FakeLLM()
    asked: list[str] = []

    status = main(
        ["eval", str(two_articles(make_wiki)), "-o", str(tmp_path / "out")],
        make_providers=lambda _: providers_with(llm),
        ask=answering(True, asked),
    )

    assert status == 0
    assert len(asked) == 1
    assert llm.calls > 0
    assert (tmp_path / "out" / "report.md").is_file()


def test_yes_skips_the_confirmation(make_wiki: MakeWiki, tmp_path: Path) -> None:
    llm = FakeLLM()

    status = main(
        ["eval", str(two_articles(make_wiki)), "-o", str(tmp_path / "out"), "--yes"],
        make_providers=lambda _: providers_with(llm),
        ask=never_asked,
    )

    assert status == 0
    assert llm.calls > 0


def test_does_not_ask_when_there_is_nothing_to_judge(make_wiki: MakeWiki, tmp_path: Path) -> None:
    wiki = make_wiki({"wiki/unlinked.md": "# Gamma\n\nNo sources.\n"})

    status = main(
        ["eval", str(wiki), "-o", str(tmp_path / "out")],
        make_providers=lambda _: providers_with(FakeLLM()),
        ask=never_asked,
    )

    assert status == 0


def test_articles_glob_and_max_articles_limit_the_run(
    make_wiki: MakeWiki, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    wiki = two_articles(make_wiki)

    def judged(*flags: str) -> list[str]:
        main(
            ["eval", str(wiki), "-o", str(tmp_path / "out"), "--yes", *flags],
            make_providers=lambda _: providers_with(FakeLLM()),
        )
        return [line for line in capsys.readouterr().err.splitlines() if line.startswith("[")]

    assert judged("--articles", "wiki/b*") == ["[1/1] wiki/beta.md"]
    assert judged("--max-articles", "1") == ["[1/1] wiki/alpha.md"]
    assert judged("--articles", "wiki/*.md", "--max-articles", "5") == [
        "[1/2] wiki/alpha.md",
        "[2/2] wiki/beta.md",
    ]


def test_max_articles_must_be_positive(make_wiki: MakeWiki) -> None:
    with pytest.raises(SystemExit):
        main(["eval", str(make_wiki({})), "--max-articles", "0"])


def estimate_of(wiki: Path, output_dir: Path, pattern: str | None = None) -> Estimate:
    """The estimate `eval` asks to confirm, which is then declined."""
    seen: list[Estimate] = []

    def decline(estimate: Estimate) -> bool:
        seen.append(estimate)
        return False

    document = evaluate(
        wiki,
        providers=providers_with(FakeLLM()),
        output_dir=output_dir,
        selection=ArticleSelection(pattern=pattern),
        confirm=decline,
    )

    assert document is None
    [estimate] = seen
    return estimate


def test_estimate_counts_articles_claims_and_calls(make_wiki: MakeWiki, tmp_path: Path) -> None:
    wiki = make_wiki(
        {
            "wiki/alpha.md": (
                "# Alpha\n\n> Raw: [w](../raw/here.md)\n\n"
                "## Colour\n\nWidgets are blue. They are round!\n\n"
                "- Gadgets are red.\n- Gizmos are green.\n\n"
                "```\ncode is not prose.\n```\n"
            ),
            "wiki/beta.md": LINKED.format(title="Beta"),
            "raw/here.md": RAW,
        }
    )

    estimate = estimate_of(wiki, tmp_path / "out", "wiki/alpha.md")

    assert estimate.articles == 1
    # Four sentences or list items, about 1.5 Claims each.
    assert estimate.claims == 6
    # One extraction, then each Claim judged against the one linked Raw Source.
    assert len(estimate.calls) == 1 + 6
    assert estimate.input_tokens > 6 * JUDGE_PROMPT_CHARS // 4


LONG_RAW = "# Long\n\n" + "\n\n".join(f"Widget {n} is blue and round." * 10 for n in range(200))


def test_estimate_expects_some_claims_to_compare_two_linked_raw_sources(
    make_wiki: MakeWiki, tmp_path: Path
) -> None:
    sentences = " ".join(f"Widget {n} is blue." for n in range(20))
    wiki = make_wiki(
        {
            "wiki/alpha.md": (
                f"# Alpha\n\n> Raw: [w](../raw/here.md); [v](../raw/there.md)\n\n{sentences}\n"
            ),
            "raw/here.md": LONG_RAW,
            "raw/there.md": LONG_RAW,
        }
    )

    estimate = estimate_of(wiki, tmp_path / "out")

    assert estimate.claims == 30
    # One extraction, 15% of the Claims (rounded up) judged once against both Raw Sources, and the
    # other 25 judged against each.
    assert len(estimate.calls) == 1 + 5 + 25 * 2
    both_whole = 2 * len(LONG_RAW) // 4
    assert sum(call.input_tokens > both_whole for call in estimate.calls) == 5


def test_estimate_expects_no_comparison_with_one_linked_raw_source(
    make_wiki: MakeWiki, tmp_path: Path
) -> None:
    wiki = make_wiki({"wiki/alpha.md": LINKED.format(title="Alpha"), "raw/here.md": LONG_RAW})

    estimate = estimate_of(wiki, tmp_path / "out")

    assert len(estimate.calls) == 1 + 3
    assert all(call.input_tokens < len(LONG_RAW) // 4 for call in estimate.calls)


def test_judge_prompt_size_is_on_record() -> None:
    """The estimate counts DeepEval's prompt at this size; a DeepEval upgrade may change it."""
    prompts: list[str] = []
    llm = FakeLLM(prompts=prompts)

    Judge(llm).judge("", "")

    [prompt] = prompts
    assert abs(len(prompt) - JUDGE_PROMPT_CHARS) <= JUDGE_PROMPT_CHARS // 10


def test_dry_run_needs_no_api_key(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)

    assert AnthropicLLM("claude-haiku-5-5").name == "claude-haiku-5-5"


def test_warns_when_the_articles_glob_matches_nothing(
    make_wiki: MakeWiki, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    status = main(
        [
            *["eval", str(two_articles(make_wiki)), "-o", str(tmp_path / "out")],
            *["--dry-run", "--articles", "wiki/typo*"],
        ],
        make_providers=lambda _: providers_with(FakeLLM()),
        ask=never_asked,
    )

    assert status == 0
    assert "matches no Article" in capsys.readouterr().err


def test_findings_json_records_what_the_run_took(make_wiki: MakeWiki, tmp_path: Path) -> None:
    llm = FakeLLM(
        name="claude-haiku-5-5",
        claims={"# Alpha": [("Widgets are blue.", "Widgets are blue.")]},
    )
    out = tmp_path / "out"

    evaluate(two_articles(make_wiki), providers=providers_with(llm), output_dir=out)

    usage = json.loads((out / "findings.json").read_text(encoding="utf-8"))["usage"]
    made = llm.calls_made
    assert usage["claims"] == 1
    assert usage["llm_calls"] == llm.calls == len(made) == 3
    assert usage["input_tokens"] == sum(call.input_tokens for call in made)
    assert usage["output_tokens"] == sum(call.output_tokens for call in made)
    assert usage["cost_usd"] == pytest.approx(sum(PRICES["claude-haiku-5-5"].cost(c) for c in made))
    assert usage["duration_seconds"] >= 0
    assert "LLM calls: 3" in (out / "report.md").read_text(encoding="utf-8")


def test_cost_is_unknown_for_a_model_with_no_price(make_wiki: MakeWiki, tmp_path: Path) -> None:
    out = tmp_path / "out"

    evaluate(
        two_articles(make_wiki), providers=providers_with(FakeLLM(name="other")), output_dir=out
    )

    assert (
        json.loads((out / "findings.json").read_text(encoding="utf-8"))["usage"]["cost_usd"] is None
    )


def test_check_records_no_usage(make_wiki: MakeWiki, tmp_path: Path) -> None:
    out = tmp_path / "out"

    check(two_articles(make_wiki), output_dir=out)

    assert json.loads((out / "findings.json").read_text(encoding="utf-8"))["usage"] is None


def test_prints_the_actual_values_beside_the_estimate(
    make_wiki: MakeWiki, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    llm = FakeLLM(
        name="claude-haiku-5-5", claims={"# Alpha": [("Widgets are blue.", "Widgets are blue.")]}
    )

    main(
        ["eval", str(two_articles(make_wiki)), "-o", str(tmp_path / "out"), "--yes"],
        make_providers=lambda _: providers_with(llm),
    )

    actual = capsys.readouterr().out.split("Actual")[1]
    assert "Articles:  2 (estimated 2)" in actual
    assert "Claims:    1 (estimated about 6)" in actual
    assert "LLM calls: 3 (estimated about 8)" in actual
    assert "Cost:      $0.0001 (estimated under $0.01)" in actual
    assert "Duration:  " in actual


def test_anthropic_llm_counts_the_tokens_the_api_reports() -> None:
    llm = replying("end_turn", ['{"answer": "yes"}'])

    llm.generate("question", Answer)
    llm.generate("question", Answer)

    assert llm.calls_made == (LLMCall(120, 7), LLMCall(120, 7))


class Answer(BaseModel):
    answer: str


@pytest.mark.parametrize(
    ("stop_reason", "content", "reason"),
    [
        ("max_tokens", ['{"answer": "ye'], NotJudgedReason.CUT_OFF_ANSWER),
        ("max_tokens", [], NotJudgedReason.CUT_OFF_ANSWER),
        ("model_context_window_exceeded", ['{"ans'], NotJudgedReason.CUT_OFF_ANSWER),
        ("refusal", ["I can't help with that."], NotJudgedReason.REFUSED_ANSWER),
        ("refusal", [], NotJudgedReason.REFUSED_ANSWER),
        ("end_turn", ["yes"], NotJudgedReason.UNREADABLE_ANSWER),
        ("end_turn", ['{"reply": "yes"}'], NotJudgedReason.UNREADABLE_ANSWER),
        ("end_turn", [], NotJudgedReason.UNREADABLE_ANSWER),
    ],
)
def test_anthropic_llm_recognizes_a_broken_answer_and_counts_its_tokens(
    stop_reason: str, content: list[str], reason: NotJudgedReason
) -> None:
    llm = replying(stop_reason, content)

    with pytest.raises(BrokenAnswerError) as broken:
        llm.generate("question", Answer)

    assert broken.value.reason is reason
    assert llm.calls_made == (LLMCall(120, 7),)


def test_anthropic_llm_reads_an_answer_in_the_schema_it_asked_for() -> None:
    requests: list[dict[str, Any]] = []

    answer = replying("end_turn", ['{"answer": "yes"}'], requests).generate("question", Answer)

    assert answer == Answer(answer="yes")
    [request] = requests
    assert request["output_config"]["format"]["type"] == "json_schema"
    assert list(request["output_config"]["format"]["schema"]["properties"]) == ["answer"]


def replying(
    stop_reason: str, content: list[str], requests: list[dict[str, Any]] | None = None
) -> AnthropicLLM:
    """The real client, with a fake reply in place of the network."""

    def reply(request: httpx2.Request) -> httpx2.Response:
        if requests is not None:
            requests.append(json.loads(request.content))
        message = {
            "id": "msg_1",
            "type": "message",
            "role": "assistant",
            "model": "claude-haiku-5-5",
            "content": [{"type": "text", "text": text} for text in content],
            "stop_reason": stop_reason,
            "stop_sequence": None,
            "usage": {"input_tokens": 120, "output_tokens": 7},
        }
        return httpx2.Response(200, json=message)

    http_client = httpx2.Client(transport=httpx2.MockTransport(reply))
    client = anthropic.Anthropic(api_key="not-a-key", http_client=http_client)
    return AnthropicLLM("claude-haiku-5-5", client=client)
