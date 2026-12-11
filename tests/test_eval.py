"""`eval` through the application entry point, with a scripted LLM."""

import json
from pathlib import Path
from typing import Any

from conftest import RAW, MakeWiki, tree_hash
from fakes import CONTRADICTED, NOT_FOUND, SUPPORTED, FakeLLM

from llm_wiki_eval.cli import evaluate
from llm_wiki_eval.core import Providers

ARTICLE = """# Widgets

> Sources: Example, 2026-01-01
> Raw: [widgets](../../raw/widgets/here.md)

Widgets are blue.
Every widget is red inside.
"""


def output(output_dir: Path) -> dict[str, Any]:
    return json.loads((output_dir / "findings.json").read_text(encoding="utf-8"))


def test_reports_a_claim_its_raw_source_contradicts(make_wiki: MakeWiki, tmp_path: Path) -> None:
    wiki = make_wiki({"wiki/widgets/colour.md": ARTICLE, "raw/widgets/here.md": RAW})
    llm = FakeLLM(
        claims={
            "# Widgets": [
                ("Widgets are blue.", "Widgets are blue."),
                ("Widgets are red inside.", "Every widget is red inside."),
            ]
        },
        verdicts={
            ("Widgets are red inside.", "Widgets are blue."): (CONTRADICTED, "They are blue.")
        },
    )
    out = tmp_path / "out"

    evaluate(wiki, providers=Providers(llm=llm), output_dir=out)

    assert output(out)["findings"] == [
        {
            "type": "unsupported_claim",
            "location": {"path": "wiki/widgets/colour.md", "line": 7},
            "claim": "Widgets are red inside.",
            "article_quote": "Every widget is red inside.",
            "verdict": "contradicted",
            "sources": [
                {
                    "raw_source": "raw/widgets/here.md",
                    "verdict": "contradicted",
                    "reason": "They are blue.",
                    "passage": None,
                }
            ],
        }
    ]
    assert [(a["path"], a["faithfulness_score"]) for a in output(out)["articles"]] == [
        ("wiki/widgets/colour.md", 0.5)
    ]


def test_a_claim_no_linked_raw_source_backs_up_is_unsupported_and_not_found(
    make_wiki: MakeWiki, tmp_path: Path
) -> None:
    wiki = make_wiki({"wiki/widgets/colour.md": ARTICLE, "raw/widgets/here.md": RAW})
    llm = FakeLLM(
        claims={"# Widgets": [("Widgets are red inside.", "Every widget is red inside.")]},
        verdicts={
            ("Widgets are red inside.", "Widgets are blue."): (NOT_FOUND, "Insides not covered.")
        },
    )
    out = tmp_path / "out"

    evaluate(wiki, providers=Providers(llm=llm), output_dir=out)

    [finding] = output(out)["findings"]
    assert finding["verdict"] == "not_found"
    assert finding["sources"][0]["verdict"] == "not_found"
    assert finding["sources"][0]["reason"] == "Insides not covered."
    assert output(out)["articles"][0]["faithfulness_score"] == 0.0


TWO_SOURCES = """# Widgets

> Raw: [one](../../raw/widgets/one.md); [two](../../raw/widgets/two.md)

Widgets are blue.
"""


def test_a_claim_one_linked_raw_source_supports_is_not_reported(
    make_wiki: MakeWiki, tmp_path: Path
) -> None:
    wiki = make_wiki(
        {
            "wiki/widgets/colour.md": TWO_SOURCES,
            "raw/widgets/one.md": "# One\n\nWidgets come in boxes.\n",
            "raw/widgets/two.md": "# Two\n\nWidgets are blue.\n",
        }
    )
    llm = FakeLLM(
        claims={"# Widgets": [("Widgets are blue.", "Widgets are blue.")]},
        verdicts={("Widgets are blue.", "Widgets come in boxes."): (NOT_FOUND, "No colour.")},
    )
    out = tmp_path / "out"

    evaluate(wiki, providers=Providers(llm=llm), output_dir=out)

    assert output(out)["findings"] == []
    [article] = output(out)["articles"]
    assert article["faithfulness_score"] == 1.0
    [claim] = article["claims"]
    assert [(v["raw_source"], v["verdict"]) for v in claim["verdicts"]] == [
        ("raw/widgets/one.md", "not_found"),
        ("raw/widgets/two.md", "supported"),
    ]


def claims_in(output_dir: Path) -> list[dict[str, Any]]:
    return [
        claim["claim"] for article in output(output_dir)["articles"] for claim in article["claims"]
    ]


def test_a_misquoted_claim_is_located_by_asking_for_its_quote_again(
    make_wiki: MakeWiki, tmp_path: Path
) -> None:
    wiki = make_wiki({"wiki/widgets/colour.md": ARTICLE, "raw/widgets/here.md": RAW})
    llm = FakeLLM(
        claims={"# Widgets": [("Widgets are red inside.", "widgets are red inside")]},
        requotes={"Widgets are red inside.": ["Every widget is red inside."]},
    )
    out = tmp_path / "out"

    evaluate(wiki, providers=Providers(llm=llm), output_dir=out)

    assert claims_in(out) == [
        {
            "text": "Widgets are red inside.",
            "article_quote": "Every widget is red inside.",
            "location": {"path": "wiki/widgets/colour.md", "line": 7},
        }
    ]


def test_a_claim_whose_quote_is_still_not_found_is_kept_without_a_line(
    make_wiki: MakeWiki, tmp_path: Path
) -> None:
    wiki = make_wiki({"wiki/widgets/colour.md": ARTICLE, "raw/widgets/here.md": RAW})
    llm = FakeLLM(
        claims={"# Widgets": [("Widgets are red inside.", "widgets are red inside")]},
        requotes={
            "Widgets are red inside.": ["widgets: red inside", "Every widget is red inside."]
        },
        verdicts={
            ("Widgets are red inside.", "Widgets are blue."): (CONTRADICTED, "They are blue.")
        },
    )
    out = tmp_path / "out"

    evaluate(wiki, providers=Providers(llm=llm), output_dir=out)

    assert claims_in(out) == [
        {
            "text": "Widgets are red inside.",
            "article_quote": "widgets are red inside",
            "location": {"path": "wiki/widgets/colour.md", "line": None},
        }
    ]
    [finding] = output(out)["findings"]
    assert finding["location"] == {"path": "wiki/widgets/colour.md", "line": None}
    report = (out / "report.md").read_text(encoding="utf-8")
    assert (
        "**Unsupported Claim (Contradicted)** (line not found): Widgets are red inside." in report
    )


def test_does_not_judge_an_article_that_links_to_no_raw_source(
    make_wiki: MakeWiki, tmp_path: Path
) -> None:
    wiki = make_wiki({"wiki/widgets/colour.md": "# Widgets\n\nWidgets are blue.\n"})
    llm = FakeLLM(claims={"# Widgets": [("Widgets are blue.", "Widgets are blue.")]})
    out = tmp_path / "out"

    evaluate(wiki, providers=Providers(llm=llm), output_dir=out)

    assert llm.calls == 0
    assert output(out)["articles"] == []
    assert output(out)["articles_checked"] == 0


def test_records_the_model_that_judged(make_wiki: MakeWiki, tmp_path: Path) -> None:
    wiki = make_wiki({"wiki/widgets/colour.md": ARTICLE, "raw/widgets/here.md": RAW})
    out = tmp_path / "out"

    evaluate(wiki, providers=Providers(llm=FakeLLM(name="claude-test-1")), output_dir=out)

    assert output(out)["model"] == "claude-test-1"
    assert "Model: `claude-test-1`" in (out / "report.md").read_text(encoding="utf-8")


def test_report_shows_each_unsupported_claim_with_its_evidence(
    make_wiki: MakeWiki, tmp_path: Path
) -> None:
    wiki = make_wiki({"wiki/widgets/colour.md": ARTICLE, "raw/widgets/here.md": RAW})
    llm = FakeLLM(
        claims={
            "# Widgets": [
                ("Widgets are blue.", "Widgets are blue."),
                ("Widgets are red inside.", "Every widget is red inside."),
            ]
        },
        verdicts={
            ("Widgets are red inside.", "Widgets are blue."): (CONTRADICTED, "They are blue.")
        },
    )
    out = tmp_path / "out"

    evaluate(wiki, providers=Providers(llm=llm), output_dir=out)

    report = (out / "report.md").read_text(encoding="utf-8")
    assert "| Unsupported Claim (Contradicted) | 1 |" in report
    assert "| wiki/widgets/colour.md | 50% | 2 |" in report
    assert (
        "### wiki/widgets/colour.md\n\n"
        "- **Unsupported Claim (Contradicted)** (line 7): Widgets are red inside.\n"
        '  - Article text: "Every widget is red inside."\n'
        "  - `raw/widgets/here.md`: **Contradicted**. They are blue. "
        "(Judged against the whole Raw Source.)"
    ) in report


def test_leaves_the_wiki_unchanged(make_wiki: MakeWiki, tmp_path: Path) -> None:
    wiki = make_wiki(
        {
            "wiki/index.md": "# Index\n",
            "wiki/widgets/colour.md": ARTICLE,
            "raw/widgets/here.md": RAW,
        }
    )
    llm = FakeLLM(
        claims={"# Widgets": [("Widgets are red inside.", "red inside")]},
        verdicts={
            ("Widgets are red inside.", "Widgets are blue."): (CONTRADICTED, "They are blue.")
        },
    )
    before = tree_hash(wiki)

    evaluate(wiki, providers=Providers(llm=llm), output_dir=tmp_path / "out")

    assert tree_hash(wiki) == before


def test_a_quote_also_in_the_title_is_located_in_the_body(
    make_wiki: MakeWiki, tmp_path: Path
) -> None:
    article = "# Widgets are blue\n\n> Raw: [w](../../raw/widgets/here.md)\n\nWidgets are blue.\n"
    wiki = make_wiki({"wiki/widgets/colour.md": article, "raw/widgets/here.md": RAW})
    llm = FakeLLM(claims={"# Widgets": [("Widgets are blue.", "Widgets are blue")]})
    out = tmp_path / "out"

    evaluate(wiki, providers=Providers(llm=llm), output_dir=out)

    assert [claim["location"]["line"] for claim in claims_in(out)] == [5]


CODE_RAW = """# Widgets V2

> Source: https://example.com/widgets
> Branch: V2

The widget API:

```js
widget.paint("blue");
```
"""


def test_judges_against_the_whole_raw_source_including_its_header_and_code(
    make_wiki: MakeWiki, tmp_path: Path
) -> None:
    wiki = make_wiki({"wiki/widgets/colour.md": ARTICLE, "raw/widgets/here.md": CODE_RAW})
    llm = FakeLLM(
        claims={"# Widgets": [("Widgets are red inside.", "Every widget is red inside.")]},
        verdicts={
            ("Widgets are red inside.", 'widget.paint("blue");'): (CONTRADICTED, "Painted blue."),
            ("Widgets are blue.", "Branch: V2"): (CONTRADICTED, "Not in V2."),
        },
    )
    llm.claims["# Widgets"].append(("Widgets are blue.", "Widgets are blue."))
    out = tmp_path / "out"

    evaluate(wiki, providers=Providers(llm=llm), output_dir=out)

    assert [(f["claim"], f["sources"][0]["reason"]) for f in output(out)["findings"]] == [
        ("Widgets are red inside.", "Painted blue."),
        ("Widgets are blue.", "Not in V2."),
    ]


def test_stores_each_judged_raw_source_once(make_wiki: MakeWiki, tmp_path: Path) -> None:
    wiki = make_wiki({"wiki/widgets/colour.md": ARTICLE, "raw/widgets/here.md": CODE_RAW})
    llm = FakeLLM(
        claims={
            "# Widgets": [
                ("Widgets are blue.", "Widgets are blue."),
                ("Widgets are red inside.", "Every widget is red inside."),
            ]
        },
        verdicts={("Widgets are red inside.", "Branch: V2"): (CONTRADICTED, "Blue.")},
    )
    out = tmp_path / "out"

    evaluate(wiki, providers=Providers(llm=llm), output_dir=out)

    assert output(out)["raw_sources"] == {"raw/widgets/here.md": CODE_RAW}
    findings_file = (out / "findings.json").read_text(encoding="utf-8")
    assert findings_file.count('widget.paint(\\"blue\\")') == 1
    assert 'widget.paint("blue")' not in (out / "report.md").read_text(encoding="utf-8")


V1_V2 = """# Widgets

> Raw: [v1](../../raw/widgets/v1.md); [v2](../../raw/widgets/v2.md)

Widgets are blue.
"""

V1_RAW = "# Widgets V1\n\nWidgets are blue.\n"
V2_RAW = "# Widgets V2\n\nWidgets are green.\n"


def blended_wiki(make_wiki: MakeWiki, article: str) -> Path:
    return make_wiki(
        {
            "wiki/widgets/colour.md": article,
            "raw/widgets/v1.md": V1_RAW,
            "raw/widgets/v2.md": V2_RAW,
        }
    )


def blending_llm() -> FakeLLM:
    return FakeLLM(
        claims={"# Widgets": [("Widgets are blue.", "Widgets are blue.")]},
        verdicts={
            ("Widgets are blue.", "Widgets V1"): (SUPPORTED, "V1 says blue."),
            ("Widgets are blue.", "Widgets are green."): (CONTRADICTED, "V2 says green."),
        },
    )


def test_a_claim_one_linked_raw_source_supports_and_another_contradicts_is_blended(
    make_wiki: MakeWiki, tmp_path: Path
) -> None:
    wiki = blended_wiki(make_wiki, V1_V2)
    out = tmp_path / "out"

    evaluate(wiki, providers=Providers(llm=blending_llm()), output_dir=out)

    assert output(out)["findings"] == [
        {
            "type": "blended_contradiction",
            "location": {"path": "wiki/widgets/colour.md", "line": 5},
            "claim": "Widgets are blue.",
            "article_quote": "Widgets are blue.",
            "supported_by": [
                {
                    "raw_source": "raw/widgets/v1.md",
                    "verdict": "supported",
                    "reason": "V1 says blue.",
                    "passage": None,
                }
            ],
            "contradicted_by": [
                {
                    "raw_source": "raw/widgets/v2.md",
                    "verdict": "contradicted",
                    "reason": "V2 says green.",
                    "passage": None,
                }
            ],
        }
    ]
    assert output(out)["raw_sources"] == {
        "raw/widgets/v1.md": V1_RAW,
        "raw/widgets/v2.md": V2_RAW,
    }


def test_a_claim_under_a_disputed_block_is_not_blended(make_wiki: MakeWiki, tmp_path: Path) -> None:
    annotated = V1_V2 + "\n> **Status: Disputed**\n> V1 says blue; V2 says green.\n"
    wiki = blended_wiki(make_wiki, annotated)
    out = tmp_path / "out"

    evaluate(wiki, providers=Providers(llm=blending_llm()), output_dir=out)

    assert output(out)["findings"] == []


def test_a_disputed_block_elsewhere_in_the_article_does_not_cover_the_claim(
    make_wiki: MakeWiki, tmp_path: Path
) -> None:
    elsewhere = V1_V2 + "\nWidgets are round.\n\n> **Status: Disputed**\n> Round or square.\n"
    wiki = blended_wiki(make_wiki, elsewhere)
    out = tmp_path / "out"

    evaluate(wiki, providers=Providers(llm=blending_llm()), output_dir=out)

    assert [f["type"] for f in output(out)["findings"]] == ["blended_contradiction"]


def test_report_shows_a_blended_contradiction_with_both_raw_sources(
    make_wiki: MakeWiki, tmp_path: Path
) -> None:
    wiki = blended_wiki(make_wiki, V1_V2)
    out = tmp_path / "out"

    evaluate(wiki, providers=Providers(llm=blending_llm()), output_dir=out)

    report = (out / "report.md").read_text(encoding="utf-8")
    assert "| Blended Contradiction | 1 |" in report
    assert (
        "- **Blended Contradiction** (line 5): Widgets are blue.\n"
        '  - Article text: "Widgets are blue."\n'
        "  - `raw/widgets/v1.md`: **Supported**. V1 says blue. "
        "(Judged against the whole Raw Source.)\n"
        "  - `raw/widgets/v2.md`: **Contradicted**. V2 says green. "
        "(Judged against the whole Raw Source.)\n"
        "  - No `Status: Disputed` block marks the disagreement."
    ) in report
