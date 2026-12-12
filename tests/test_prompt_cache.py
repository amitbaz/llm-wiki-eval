"""Judge prompts about the same Raw Source text share their start, so the provider can cache it."""

import json
from pathlib import Path
from typing import Any

import pytest
from conftest import MakeWiki
from fakes import CONTRADICTED, FakeLLM, providers_with

from llm_wiki_eval.cli import evaluate, main
from llm_wiki_eval.cli.providers import cost_usd
from llm_wiki_eval.core import RetrievalMode

BLUE, ROUND, HEAVY = "Widgets are blue.", "Widgets are round.", "Widgets are heavy."
ARTICLE = f"# Widgets\n\n> Raw: {{links}}\n\n{BLUE}\n\n{ROUND}\n\n{HEAVY}\n"
ONE = "# One\n\nWidgets can be blue, round and heavy.\n"
TWO = "# Two\n\nWidgets can be blue, round and light.\n"


def a_wiki(make_wiki: MakeWiki, **raw_sources: str) -> Path:
    links = "; ".join(f"[{name}](../raw/{name}.md)" for name in raw_sources)
    raw = {f"raw/{name}.md": text for name, text in raw_sources.items()}
    return make_wiki({"wiki/widgets.md": ARTICLE.format(links=links), **raw})


def an_llm(*claims: str, comparative: tuple[str, ...] = ()) -> FakeLLM:
    return FakeLLM(
        name="claude-haiku-5-5",
        claims={"# Widgets": [(claim, claim) for claim in claims]},
        comparative=comparative,
    )


def run(wiki: Path, out: Path, llm: FakeLLM, **options: Any) -> dict[str, Any]:
    evaluate(wiki, providers=providers_with(llm), output_dir=out, **options)
    return json.loads((out / "findings.json").read_text(encoding="utf-8"))


@pytest.mark.parametrize("retrieval", RetrievalMode)
def test_claims_judged_against_the_same_text_find_it_in_the_cache(
    make_wiki: MakeWiki, tmp_path: Path, retrieval: RetrievalMode
) -> None:
    llm = an_llm(BLUE, ROUND, HEAVY)

    run(a_wiki(make_wiki, one=ONE, two=TWO), tmp_path / "out", llm, retrieval=retrieval)

    _, *judging = llm.calls_made
    assert [call.cache_write_tokens > 0 for call in judging] == [True, True] + [False] * 4
    assert [call.cache_read_tokens > 0 for call in judging] == [False, False] + [True] * 4
    for shared in llm.shared[1:]:
        assert (ONE in shared) != (TWO in shared)


def test_comparative_claims_find_the_raw_sources_in_the_cache(
    make_wiki: MakeWiki, tmp_path: Path
) -> None:
    llm = an_llm(BLUE, ROUND, comparative=(BLUE, ROUND))

    run(a_wiki(make_wiki, one=ONE, two=TWO), tmp_path / "out", llm)

    _, first, second = llm.calls_made
    assert first.cache_write_tokens == second.cache_read_tokens > 0
    assert ONE in llm.shared[1]
    assert TWO in llm.shared[1]


def test_usage_and_cost_count_cached_tokens(make_wiki: MakeWiki, tmp_path: Path) -> None:
    llm = an_llm(BLUE, ROUND, HEAVY)

    usage = run(a_wiki(make_wiki, one=ONE), tmp_path / "out", llm)["usage"]

    _, first, second, third = llm.calls_made
    assert usage["cache_write_tokens"] == first.cache_write_tokens > 0
    assert usage["cache_read_tokens"] == second.cache_read_tokens + third.cache_read_tokens > 0
    assert usage["input_tokens"] == sum(len(prompt.split()) for prompt in llm.prompts)
    assert usage["cost_usd"] == pytest.approx(cost_usd(llm.calls_made, "claude-haiku-5-5"))
    report = (tmp_path / "out" / "report.md").read_text(encoding="utf-8")
    assert f"input, {usage['cache_read_tokens']:,} of it cached," in report


def test_prints_the_tokens_read_from_the_cache_beside_the_estimate(
    make_wiki: MakeWiki, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    llm = an_llm(BLUE, ROUND, HEAVY)

    main(
        ["eval", str(a_wiki(make_wiki, one=ONE)), "-o", str(tmp_path / "out"), "--yes"],
        make_providers=lambda _: providers_with(llm),
    )

    estimate, actual = capsys.readouterr().out.split("Actual")
    read = sum(call.cache_read_tokens for call in llm.every_call)
    assert "of it cached," in estimate
    assert f"input, {read:,} of it cached," in actual


def test_a_text_only_one_claim_is_judged_against_is_not_cached(
    make_wiki: MakeWiki, tmp_path: Path
) -> None:
    """Caching costs more than it saves when nothing reads it."""
    llm = an_llm(BLUE)

    usage = run(a_wiki(make_wiki, one=ONE, two=TWO), tmp_path / "out", llm)["usage"]

    assert usage["llm_calls"] == 3
    assert usage["cache_write_tokens"] == 0


def test_claims_that_share_a_text_are_judged_one_after_another(
    make_wiki: MakeWiki, tmp_path: Path
) -> None:
    """So that it is still cached, however many other Claims the Article has between them."""
    llm = an_llm(BLUE, ROUND, HEAVY, comparative=(BLUE, HEAVY))
    llm.verdicts = {
        (ROUND, "Widgets can"): (CONTRADICTED, "No."),
        (HEAVY, "Widgets can"): (CONTRADICTED, "No."),
    }

    document = run(a_wiki(make_wiki, one=ONE, two=TWO), tmp_path / "out", llm)

    _, blue, heavy, *plain = llm.prompts
    assert BLUE in blue
    assert HEAVY in heavy
    assert all(ROUND in prompt for prompt in plain)
    [article] = document["articles"]
    in_article_order = [judged["claim"]["text"] for judged in article["claims"]]
    assert in_article_order == [BLUE, ROUND, HEAVY]
    assert [finding["claim"] for finding in document["findings"]] == [ROUND, HEAVY]
