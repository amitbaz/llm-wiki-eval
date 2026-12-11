"""`eval` shows an estimate and asks before it spends on LLM calls."""

from collections.abc import Callable
from pathlib import Path

import pytest
from conftest import RAW, MakeWiki
from fakes import FakeLLM

from llm_wiki_eval.checks import ArticleSelection, Estimate
from llm_wiki_eval.cli import evaluate, main
from llm_wiki_eval.cli.providers import AnthropicLLM
from llm_wiki_eval.core import Providers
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
        make_providers=lambda _: Providers(llm),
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
    assert "Dry run" in out


def test_asks_before_judging_and_judges_nothing_when_declined(
    make_wiki: MakeWiki, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    llm = FakeLLM()
    asked: list[str] = []

    status = main(
        ["eval", str(two_articles(make_wiki)), "-o", str(tmp_path / "out")],
        make_providers=lambda _: Providers(llm),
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
        make_providers=lambda _: Providers(llm),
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
        make_providers=lambda _: Providers(llm),
        ask=never_asked,
    )

    assert status == 0
    assert llm.calls > 0


def test_does_not_ask_when_there_is_nothing_to_judge(make_wiki: MakeWiki, tmp_path: Path) -> None:
    wiki = make_wiki({"wiki/unlinked.md": "# Gamma\n\nNo sources.\n"})

    status = main(
        ["eval", str(wiki), "-o", str(tmp_path / "out")],
        make_providers=lambda _: Providers(FakeLLM()),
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
            make_providers=lambda _: Providers(FakeLLM()),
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


def test_estimate_counts_articles_claims_and_calls(make_wiki: MakeWiki, tmp_path: Path) -> None:
    wiki = make_wiki(
        {
            "wiki/alpha.md": (
                "# Alpha\n\n> Raw: [w](../raw/here.md); [v](../raw/there.md)\n\n"
                "## Colour\n\nWidgets are blue. They are round!\n\n"
                "- Gadgets are red.\n- Gizmos are green.\n\n"
                "```\ncode is not prose.\n```\n"
            ),
            "wiki/beta.md": LINKED.format(title="Beta"),
            "raw/here.md": RAW,
            "raw/there.md": RAW,
        }
    )
    seen: list[Estimate] = []

    def decline(estimate: Estimate) -> bool:
        seen.append(estimate)
        return False

    document = evaluate(
        wiki,
        providers=Providers(FakeLLM()),
        output_dir=tmp_path / "out",
        selection=ArticleSelection(pattern="wiki/alpha.md"),
        confirm=decline,
    )

    [estimate] = seen
    assert document is None
    assert estimate.articles == 1
    # Four sentences or list items, about 1.5 Claims each.
    assert estimate.claims == 6
    # One extraction, then each Claim judged against each of the two linked Raw Sources.
    assert len(estimate.calls) == 1 + 6 * 2
    assert estimate.input_tokens > 6 * 2 * JUDGE_PROMPT_CHARS // 4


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
        make_providers=lambda _: Providers(FakeLLM()),
        ask=never_asked,
    )

    assert status == 0
    assert "matches no Article" in capsys.readouterr().err
