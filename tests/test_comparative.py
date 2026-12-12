"""Comparative Claims through `eval`: judged once, against all linked Raw Sources together."""

import json
from pathlib import Path
from typing import Any

import pytest
from conftest import MakeWiki
from fakes import (
    CONTRADICTED,
    NOT_FOUND,
    SUPPORTED,
    FakeLLM,
    InterruptedRunError,
    providers_with,
)

from llm_wiki_eval.cli import evaluate
from llm_wiki_eval.core import RetrievalMode

V1 = "raw/widgets/v1.md"
V2 = "raw/widgets/v2.md"
V1_RAW = """# Widgets

> Source: https://example.com/widgets
> Branch: V1

Widgets are blue.
"""
V2_RAW = """# Widgets

> Source: https://example.com/widgets
> Branch: V2

Widgets are blue. Widgets can spin.
"""
ARTICLE = """# Widgets

> Raw: [v1](../../raw/widgets/v1.md); [v2](../../raw/widgets/v2.md)

The V2 docs add spinning. Widgets are blue.
"""
ADDS = "The V2 docs add spinning."
BLUE = "Widgets are blue."


def versioned_wiki(make_wiki: MakeWiki, **others: str) -> Path:
    """Both versions linked by the Article; `others` are Raw Sources it does not link to."""
    unlinked = {f"raw/widgets/{name}.md": text for name, text in others.items()}
    return make_wiki({"wiki/widgets/spin.md": ARTICLE, V1: V1_RAW, V2: V2_RAW, **unlinked})


def comparing_llm(answer: str = SUPPORTED, reason: str = "V1 has no spinning.") -> FakeLLM:
    return FakeLLM(
        claims={"# Widgets": [(ADDS, ADDS)]},
        comparative=(ADDS,),
        verdicts={(ADDS, "Branch: V"): (answer, reason)},
    )


def run(wiki: Path, out: Path, llm: FakeLLM, **options: Any) -> dict[str, Any]:
    evaluate(wiki, providers=providers_with(llm), output_dir=out, **options)
    return json.loads((out / "findings.json").read_text(encoding="utf-8"))


def test_a_comparative_claim_the_raw_sources_contradict_is_unsupported_and_lists_them_all(
    make_wiki: MakeWiki, tmp_path: Path
) -> None:
    llm = comparing_llm(CONTRADICTED, "V1 spins too.")

    document = run(versioned_wiki(make_wiki), tmp_path / "out", llm)

    assert document["findings"] == [
        {
            "type": "unsupported_claim",
            "location": {"path": "wiki/widgets/spin.md", "line": 5},
            "claim": ADDS,
            "article_quote": ADDS,
            "comparative": True,
            "verdict": "contradicted",
            "sources": [],
            "joint_verdict": {
                "raw_sources": [V1, V2],
                "verdict": "contradicted",
                "reason": "V1 spins too.",
            },
        }
    ]
    assert document["raw_sources"] == {V1: V1_RAW, V2: V2_RAW}
    assert document["articles"][0]["faithfulness_score"] == 0.0


@pytest.mark.parametrize("retrieval", RetrievalMode)
def test_a_comparative_claim_the_raw_sources_bear_out_is_supported_in_one_call_with_them_all(
    make_wiki: MakeWiki, tmp_path: Path, retrieval: RetrievalMode
) -> None:
    """In hybrid mode too: passages could not show that V1 says nothing about spinning."""
    filler = "\n\n".join(f"Part {n} is about levers and springs. " * 20 for n in range(12))
    long_v1 = f"{V1_RAW}\n{filler}\n"
    wiki = make_wiki({"wiki/widgets/spin.md": ARTICLE, V1: long_v1, V2: V2_RAW})
    llm = comparing_llm()

    document = run(wiki, tmp_path / "out", llm, retrieval=retrieval)

    assert document["findings"] == []
    [article] = document["articles"]
    assert article["faithfulness_score"] == 1.0
    [judged] = article["claims"]
    assert judged["claim"]["comparative"] is True
    assert judged["verdicts"] == []
    assert judged["joint_verdict"]["raw_sources"] == [V1, V2]
    assert judged["joint_verdict"]["verdict"] == "supported"
    assert judged["joint_verdict"]["reason"]
    _, judging = llm.prompts
    assert f'"{V1}">\n{long_v1}' in judging
    assert f'"{V2}">\n{V2_RAW}' in judging
    assert f"\n{ADDS} {BLUE}\n" in judging, "the Article passage the Claim came from"


def test_a_plain_claim_beside_a_comparative_one_is_still_judged_per_raw_source(
    make_wiki: MakeWiki, tmp_path: Path
) -> None:
    llm = comparing_llm()
    llm.claims["# Widgets"].append((BLUE, BLUE))

    document = run(versioned_wiki(make_wiki), tmp_path / "out", llm)

    _, plain = document["articles"][0]["claims"]
    assert plain["claim"]["comparative"] is False
    assert [verdict["raw_source"] for verdict in plain["verdicts"]] == [V1, V2]
    assert plain["joint_verdict"] is None
    _, _, *judging = llm.prompts
    assert [("Branch: V1" in prompt, "Branch: V2" in prompt) for prompt in judging] == [
        (True, False),
        (False, True),
    ]


def test_a_comparative_claim_not_found_is_not_searched_for_in_other_raw_sources(
    make_wiki: MakeWiki, tmp_path: Path
) -> None:
    wiki = versioned_wiki(make_wiki, news="# News\n\nThe V2 docs add spinning.\n")
    llm = comparing_llm(NOT_FOUND, "Neither says.")

    document = run(wiki, tmp_path / "out", llm)

    [finding] = document["findings"]
    assert (finding["type"], finding["verdict"]) == ("unsupported_claim", "not_found")
    assert finding["comparative"] is True
    assert llm.calls == 2


def test_a_comparative_claim_with_one_linked_raw_source_is_judged_against_it_alone(
    make_wiki: MakeWiki, tmp_path: Path
) -> None:
    """The Article compares with a Raw Source it does not link to, so Not Found is right, and the
    Claim is not credited to another Raw Source."""
    one_link = ARTICLE.replace("[v1](../../raw/widgets/v1.md); ", "")
    wiki = make_wiki({"wiki/widgets/spin.md": one_link, V1: V1_RAW, V2: V2_RAW})
    llm = comparing_llm()
    llm.verdicts = {(ADDS, "Branch: V2"): (NOT_FOUND, "Only V2 is shown.")}

    document = run(wiki, tmp_path / "out", llm)

    [finding] = document["findings"]
    assert (finding["type"], finding["verdict"]) == ("unsupported_claim", "not_found")
    assert finding["comparative"] is True
    assert finding["joint_verdict"] is None
    assert [source["raw_source"] for source in finding["sources"]] == [V2]


def test_report_marks_a_comparative_claim_and_names_the_raw_sources_judged_together(
    make_wiki: MakeWiki, tmp_path: Path
) -> None:
    out = tmp_path / "out"

    run(versioned_wiki(make_wiki), out, comparing_llm(CONTRADICTED, "V1 spins too."))

    report = (out / "report.md").read_text(encoding="utf-8")
    assert "| Unsupported Claim (Contradicted) | 1 |" in report
    assert (
        f"- **Unsupported Claim (Contradicted)** (line 5): {ADDS}\n"
        f'  - Article text: "{ADDS}"\n'
        "  - Comparative Claim: it is about how Raw Sources relate.\n"
        f"  - `{V1}`, `{V2}` together: **Contradicted**. V1 spins too. "
        "(Judged against the whole Raw Sources.)"
    ) in report


def test_an_interrupted_run_keeps_the_verdict_on_a_comparative_claim(
    make_wiki: MakeWiki, tmp_path: Path
) -> None:
    wiki = versioned_wiki(make_wiki)
    interrupted = comparing_llm(CONTRADICTED, "V1 spins too.")
    interrupted.claims["# Widgets"].append((BLUE, BLUE))
    interrupted.fail_after = 2
    with pytest.raises(InterruptedRunError):
        run(wiki, tmp_path / "out", interrupted)
    resumed = comparing_llm(SUPPORTED)

    document = run(wiki, tmp_path / "out", resumed)

    assert resumed.calls == 2, "only the plain Claim is left, against each Raw Source"
    assert [finding["joint_verdict"]["reason"] for finding in document["findings"]] == [
        "V1 spins too."
    ]
