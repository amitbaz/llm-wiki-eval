"""A cut-off, refused or unreadable LLM answer costs a run one Article or Claim, not the rest."""

import json
from pathlib import Path
from typing import Any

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
