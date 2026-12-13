"""`eval` through the application entry point, with a scripted LLM."""

import json
from pathlib import Path
from typing import Any

import pytest
from conftest import RAW, MakeWiki, recorded_run, tree_hash
from fakes import CONTRADICTED, NOT_FOUND, SUPPORTED, FakeLLM, providers_with

from llm_wiki_eval.checks import ArticleSelection
from llm_wiki_eval.cli import evaluate
from llm_wiki_eval.core import RetrievalMode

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

    evaluate(wiki, providers=providers_with(llm), output_dir=out)

    assert output(out)["findings"] == [
        {
            "type": "unsupported_claim",
            "location": {"path": "wiki/widgets/colour.md", "line": 7},
            "claim": "Widgets are red inside.",
            "article_quote": "Every widget is red inside.",
            "comparative": False,
            "verdict": "contradicted",
            "sources": [
                {
                    "raw_source": "raw/widgets/here.md",
                    "verdict": "contradicted",
                    "reason": "They are blue.",
                    "passage": None,
                }
            ],
            "joint_verdict": None,
        }
    ]
    assert [(a["path"], a["faithfulness_score"]) for a in output(out)["articles"]] == [
        ("wiki/widgets/colour.md", 0.5)
    ]
    [article] = output(out)["articles"]
    assert (article["supported_claims"], article["judged_claims"]) == (1, 2)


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

    evaluate(wiki, providers=providers_with(llm), output_dir=out)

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

    evaluate(wiki, providers=providers_with(llm), output_dir=out)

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


def test_a_misquoted_claim_is_located_at_the_sentence_it_was_given_for(
    make_wiki: MakeWiki, tmp_path: Path
) -> None:
    wiki = make_wiki({"wiki/widgets/colour.md": ARTICLE, "raw/widgets/here.md": RAW})
    llm = FakeLLM(
        claims={"# Widgets": [("Widgets are red inside.", "widgets are red inside")]},
        misquoted={"Widgets are red inside.": "Every widget is red inside."},
    )
    out = tmp_path / "out"

    evaluate(wiki, providers=providers_with(llm), output_dir=out)

    assert claims_in(out) == [
        {
            "text": "Widgets are red inside.",
            "article_quote": "Every widget is red inside.",
            "location": {"path": "wiki/widgets/colour.md", "line": 7},
            "comparative": False,
            "sentence_quoted_instead": True,
        }
    ]
    assert llm.calls == 2, "the quote is not asked for again"


def test_a_misquoted_claim_of_a_table_is_kept_without_a_line(
    make_wiki: MakeWiki, tmp_path: Path
) -> None:
    wiki = make_wiki({"wiki/widgets/colour.md": ARTICLE, "raw/widgets/here.md": RAW})
    llm = FakeLLM(
        claims={"# Widgets": [("Widgets are red inside.", "widgets: red inside")]},
        verdicts={
            ("Widgets are red inside.", "Widgets are blue."): (CONTRADICTED, "They are blue.")
        },
    )
    out = tmp_path / "out"

    evaluate(wiki, providers=providers_with(llm), output_dir=out)

    assert claims_in(out) == [
        {
            "text": "Widgets are red inside.",
            "article_quote": "widgets: red inside",
            "location": {"path": "wiki/widgets/colour.md", "line": None},
            "comparative": False,
            "sentence_quoted_instead": False,
        }
    ]
    [finding] = output(out)["findings"]
    assert finding["location"] == {"path": "wiki/widgets/colour.md", "line": None}
    report = (out / "report.md").read_text(encoding="utf-8")
    assert (
        "**Unsupported Claim (Contradicted)** (line not found): Widgets are red inside." in report
    )


UNLINKED = "# Gadgets\n\nGadgets are green.\n"


def test_lists_an_article_that_links_to_no_raw_source_as_not_judged(
    make_wiki: MakeWiki, tmp_path: Path
) -> None:
    wiki = make_wiki(
        {
            "wiki/widgets/colour.md": ARTICLE,
            "wiki/widgets/gadgets.md": UNLINKED,
            "wiki/widgets/lost.md": "# Lost\n\n> Raw: [gone](../../raw/widgets/gone.md)\n\nText.\n",
            "raw/widgets/here.md": RAW,
        }
    )
    llm = FakeLLM(claims={"# Widgets": [("Widgets are blue.", "Widgets are blue.")]})
    out = tmp_path / "out"

    evaluate(wiki, providers=providers_with(llm), output_dir=out)

    assert not any("Gadgets are green." in prompt for prompt in llm.prompts)
    document = output(out)
    assert [article["path"] for article in document["articles"]] == ["wiki/widgets/colour.md"]
    assert document["articles_checked"] == 1
    assert document["articles_not_judged"] == [
        {"path": "wiki/widgets/gadgets.md", "reason": "no_raw_link"},
        {"path": "wiki/widgets/lost.md", "reason": "no_existing_raw_source"},
    ]


def test_records_the_model_that_judged(make_wiki: MakeWiki, tmp_path: Path) -> None:
    wiki = make_wiki({"wiki/widgets/colour.md": ARTICLE, "raw/widgets/here.md": RAW})
    out = tmp_path / "out"

    evaluate(wiki, providers=providers_with(FakeLLM(name="claude-test-1")), output_dir=out)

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

    evaluate(wiki, providers=providers_with(llm), output_dir=out)

    report = (out / "report.md").read_text(encoding="utf-8")
    assert "| Unsupported Claim (Contradicted) | 1 |" in report
    assert "| wiki/widgets/colour.md | 50% | 1 | 2 |" in report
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

    evaluate(wiki, providers=providers_with(llm), output_dir=tmp_path / "out")

    assert tree_hash(wiki) == before


def test_a_quote_also_in_the_title_is_located_in_the_body(
    make_wiki: MakeWiki, tmp_path: Path
) -> None:
    article = "# Widgets are blue\n\n> Raw: [w](../../raw/widgets/here.md)\n\nWidgets are blue.\n"
    wiki = make_wiki({"wiki/widgets/colour.md": article, "raw/widgets/here.md": RAW})
    llm = FakeLLM(claims={"# Widgets": [("Widgets are blue.", "Widgets are blue")]})
    out = tmp_path / "out"

    evaluate(wiki, providers=providers_with(llm), output_dir=out)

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

    evaluate(wiki, providers=providers_with(llm), output_dir=out)

    assert [(f["claim"], f["sources"][0]["reason"]) for f in output(out)["findings"]] == [
        ("Widgets are blue.", "Not in V2."),
        ("Widgets are red inside.", "Painted blue."),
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

    evaluate(wiki, providers=providers_with(llm), output_dir=out)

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

    evaluate(wiki, providers=providers_with(blending_llm()), output_dir=out)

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

    evaluate(wiki, providers=providers_with(blending_llm()), output_dir=out)

    assert output(out)["findings"] == []


def test_a_disputed_block_elsewhere_in_the_article_does_not_cover_the_claim(
    make_wiki: MakeWiki, tmp_path: Path
) -> None:
    elsewhere = V1_V2 + "\nWidgets are round.\n\n> **Status: Disputed**\n> Round or square.\n"
    wiki = blended_wiki(make_wiki, elsewhere)
    out = tmp_path / "out"

    evaluate(wiki, providers=providers_with(blending_llm()), output_dir=out)

    assert [f["type"] for f in output(out)["findings"]] == ["blended_contradiction"]


def test_report_shows_a_blended_contradiction_with_both_raw_sources(
    make_wiki: MakeWiki, tmp_path: Path
) -> None:
    wiki = blended_wiki(make_wiki, V1_V2)
    out = tmp_path / "out"

    evaluate(wiki, providers=providers_with(blending_llm()), output_dir=out)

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


MISLINKED = """# Widgets

> Raw: [boxes](../../raw/widgets/boxes.md)

Widgets are blue.
"""
BOXES_RAW = "# Boxes\n\nWidgets come in boxes.\n"
COLOURS_RAW = "# Colours\n\nWidgets are blue.\n"


def mislinked_wiki(make_wiki: MakeWiki, **others: str) -> Path:
    """The Article links to a Raw Source on boxes; `others` are Raw Sources it does not link to."""
    unlinked = {f"raw/widgets/{name}.md": text for name, text in others.items()}
    return make_wiki(
        {"wiki/widgets/colour.md": MISLINKED, "raw/widgets/boxes.md": BOXES_RAW, **unlinked}
    )


def mislinked_llm(*verdicts: tuple[str, str, str]) -> FakeLLM:
    """The linked Raw Source has nothing on the Claim; `verdicts` gives, for text of an unlinked
    one, the answer and reason."""
    claim = "Widgets are blue."
    return FakeLLM(
        claims={"# Widgets": [(claim, claim)]},
        verdicts={
            (claim, "Widgets come in boxes."): (NOT_FOUND, "No colour."),
            **{(claim, marker): (answer, reason) for marker, answer, reason in verdicts},
        },
    )


@pytest.mark.parametrize("retrieval", RetrievalMode)
def test_a_claim_only_an_unlinked_raw_source_supports_is_misattributed(
    make_wiki: MakeWiki, tmp_path: Path, retrieval: RetrievalMode
) -> None:
    wiki = mislinked_wiki(make_wiki, colours=COLOURS_RAW)
    before = tree_hash(wiki)
    llm = mislinked_llm(("# Colours", SUPPORTED, "It says blue."))
    out = tmp_path / "out"

    evaluate(wiki, providers=providers_with(llm), output_dir=out, retrieval=retrieval)

    assert output(out)["findings"] == [
        {
            "type": "misattributed_claim",
            "location": {"path": "wiki/widgets/colour.md", "line": 5},
            "claim": "Widgets are blue.",
            "article_quote": "Widgets are blue.",
            "supported_by": {
                "raw_source": "raw/widgets/colours.md",
                "verdict": "supported",
                "reason": "It says blue.",
                "passage": None,
            },
            "sources": [
                {
                    "raw_source": "raw/widgets/boxes.md",
                    "verdict": "not_found",
                    "reason": "No colour.",
                    "passage": None,
                }
            ],
        }
    ]
    assert output(out)["raw_sources"] == {
        "raw/widgets/boxes.md": BOXES_RAW,
        "raw/widgets/colours.md": COLOURS_RAW,
    }
    [article] = output(out)["articles"]
    assert article["faithfulness_score"] == 0.0, "its linked Raw Sources do not support it"
    assert tree_hash(wiki) == before


def test_a_misattributed_claim_names_the_passage_that_supports_it(
    make_wiki: MakeWiki, tmp_path: Path
) -> None:
    filler = "\n\n".join(f"Part {n} is about levers and springs. " * 20 for n in range(12))
    wiki = mislinked_wiki(make_wiki, colours=f"# Colours\n\n{filler}\n\nWidgets are blue.\n")
    llm = mislinked_llm(("# Colours", SUPPORTED, "It says blue."))
    out = tmp_path / "out"

    evaluate(wiki, providers=providers_with(llm), output_dir=out)

    [finding] = output(out)["findings"]
    passage = finding["supported_by"]["passage"]
    assert "Widgets are blue." in passage
    assert "Part 3 " not in passage


def test_an_unlinked_raw_source_worded_like_the_reformulated_query_is_found(
    make_wiki: MakeWiki, tmp_path: Path
) -> None:
    wiki = mislinked_wiki(make_wiki, paint="# Paint\n\nEvery gizmo gets an azure coat.\n")
    llm = mislinked_llm(("azure coat", SUPPORTED, "Azure is blue."))
    llm.queries = {"Widgets are blue.": "gizmo azure"}
    out = tmp_path / "out"

    evaluate(wiki, providers=providers_with(llm), output_dir=out)

    [finding] = output(out)["findings"]
    assert finding["type"] == "misattributed_claim"
    assert finding["supported_by"]["raw_source"] == "raw/widgets/paint.md"


@pytest.mark.parametrize("answer", [NOT_FOUND, CONTRADICTED])
def test_a_claim_no_raw_source_at_all_supports_is_unsupported_and_not_found(
    make_wiki: MakeWiki, tmp_path: Path, answer: str
) -> None:
    wiki = mislinked_wiki(make_wiki, colours="# Colours\n\nWidgets have colours.\n")
    out = tmp_path / "out"

    llm = mislinked_llm(("# Colours", answer, "Not blue."))
    evaluate(wiki, providers=providers_with(llm), output_dir=out)

    [finding] = output(out)["findings"]
    assert (finding["type"], finding["verdict"]) == ("unsupported_claim", "not_found")
    assert [source["raw_source"] for source in finding["sources"]] == ["raw/widgets/boxes.md"]


def test_a_claim_its_linked_raw_source_contradicts_is_unsupported_whatever_others_say(
    make_wiki: MakeWiki, tmp_path: Path
) -> None:
    wiki = mislinked_wiki(make_wiki, colours=COLOURS_RAW)
    llm = mislinked_llm(("# Colours", SUPPORTED, "It says blue."))
    llm.verdicts["Widgets are blue.", "Widgets come in boxes."] = (CONTRADICTED, "Boxes are red.")
    out = tmp_path / "out"

    evaluate(wiki, providers=providers_with(llm), output_dir=out)

    [finding] = output(out)["findings"]
    assert (finding["type"], finding["verdict"]) == ("unsupported_claim", "contradicted")


def test_report_shows_a_misattributed_claim_with_the_raw_source_that_supports_it(
    make_wiki: MakeWiki, tmp_path: Path
) -> None:
    wiki = mislinked_wiki(make_wiki, colours=COLOURS_RAW)
    llm = mislinked_llm(("# Colours", SUPPORTED, "It says blue."))
    out = tmp_path / "out"

    evaluate(wiki, providers=providers_with(llm), output_dir=out)

    report = (out / "report.md").read_text(encoding="utf-8")
    assert "| Misattributed Claim | 1 |" in report
    assert (
        "- **Misattributed Claim** (line 5): Widgets are blue.\n"
        '  - Article text: "Widgets are blue."\n'
        "  - `raw/widgets/colours.md` (not linked): **Supported**. It says blue. "
        "(Judged against the whole Raw Source.)\n"
        "  - `raw/widgets/boxes.md`: **Not Found**. No colour. "
        "(Judged against the whole Raw Source.)\n"
        "  - The Article does not link to the Raw Source that supports the Claim."
    ) in report


def test_searching_the_other_raw_sources_judges_few_and_stops_at_the_first_that_supports(
    make_wiki: MakeWiki, tmp_path: Path
) -> None:
    others = {f"other{n}": f"# Other {n}\n\nWidgets and blue things.\n" for n in range(9)}
    wiki = mislinked_wiki(make_wiki, **others)
    nowhere = mislinked_llm(("# Other", NOT_FOUND, "Not said."))
    at_once = mislinked_llm(("# Other", SUPPORTED, "It says blue."))

    evaluate(wiki, providers=providers_with(nowhere), output_dir=tmp_path / "nowhere")
    evaluate(wiki, providers=providers_with(at_once), output_dir=tmp_path / "at-once")

    # Extraction, the linked Raw Source, and the reformulated query; its passage is the same whole
    # Raw Source, so it is not judged again. Then the others.
    assert nowhere.calls == 3 + 3
    assert at_once.calls == 3 + 1


def test_an_unlinked_raw_source_naming_its_subject_only_in_the_title_is_found(
    make_wiki: MakeWiki, tmp_path: Path
) -> None:
    decoys = {f"other{n}": f"# Other {n}\n\nGadget {n} is blue.\n" for n in range(3)}
    wiki = mislinked_wiki(make_wiki, talk="# Blue widgets\n\nThat is their colour.\n", **decoys)
    llm = mislinked_llm(
        ("# Blue widgets", SUPPORTED, "The title says so."), ("# Other", NOT_FOUND, "On gadgets.")
    )
    out = tmp_path / "out"

    evaluate(wiki, providers=providers_with(llm), output_dir=out)

    [finding] = output(out)["findings"]
    assert finding["type"] == "misattributed_claim"
    assert finding["supported_by"]["raw_source"] == "raw/widgets/talk.md"


def coverage_wiki(make_wiki: MakeWiki) -> Path:
    """Two Articles that can be judged and two that link to no Raw Source, one in each folder."""
    return make_wiki(
        {
            "wiki/gadgets/size.md": UNLINKED,
            "wiki/gadgets/weight.md": ARTICLE,
            "wiki/widgets/colour.md": ARTICLE,
            "wiki/widgets/shape.md": UNLINKED,
            "raw/widgets/here.md": RAW,
        }
    )


def test_report_says_what_was_judged_and_what_was_not(make_wiki: MakeWiki, tmp_path: Path) -> None:
    out = tmp_path / "out"

    evaluate(coverage_wiki(make_wiki), providers=providers_with(FakeLLM()), output_dir=out)

    report = (out / "report.md").read_text(encoding="utf-8")
    summary = report.split("## Summary\n")[1].split("\n## ")[0]
    assert "- Articles judged: 2\n- Articles not judged: 2" in summary
    assert "Left out" not in summary
    not_judged = report.split("## Articles not judged\n")[1].split("\n## ")[0]
    assert "| wiki/gadgets/size.md | It has no Raw Link. |" in not_judged
    assert "| wiki/widgets/shape.md | It has no Raw Link. |" in not_judged
    assert "Omissions" in report.split("## Not measured\n")[1]


@pytest.mark.parametrize(
    ("selection", "not_judged", "left_out"),
    [
        (ArticleSelection(pattern="wiki/widgets/*"), ["wiki/widgets/shape.md"], 2),
        (ArticleSelection(limit=1), ["wiki/gadgets/size.md", "wiki/widgets/shape.md"], 1),
    ],
)
def test_articles_the_user_left_out_are_counted_but_not_listed_as_not_judged(
    make_wiki: MakeWiki,
    tmp_path: Path,
    selection: ArticleSelection,
    not_judged: list[str],
    left_out: int,
) -> None:
    out = tmp_path / "out"

    evaluate(
        coverage_wiki(make_wiki),
        providers=providers_with(FakeLLM()),
        output_dir=out,
        selection=selection,
    )

    document = output(out)
    assert [article["path"] for article in document["articles_not_judged"]] == not_judged
    assert document["articles_left_out"] == left_out
    report = (out / "report.md").read_text(encoding="utf-8")
    assert f"- Left out by --articles or --max-articles: {left_out}" in report


def test_reports_say_which_version_wrote_them_and_when(make_wiki: MakeWiki, tmp_path: Path) -> None:
    wiki = make_wiki({"wiki/widgets/colour.md": ARTICLE, "raw/widgets/here.md": RAW})
    out = tmp_path / "out"

    with recorded_run() as run:
        evaluate(wiki, providers=providers_with(FakeLLM()), output_dir=out)

    run.is_in(output(out), (out / "report.md").read_text(encoding="utf-8"))
