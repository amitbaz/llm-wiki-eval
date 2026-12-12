"""`eval` accounts for every sentence of an Article: none is skipped silently."""

import json
from pathlib import Path
from typing import Any

import pytest
from conftest import RAW, MakeWiki
from fakes import CONTRADICTED, FakeLLM, InterruptedRunError, providers_with, sentences_asked

from llm_wiki_eval.cli import evaluate, main
from llm_wiki_eval.core import NotJudgedReason

BLUE, ROUND, HEAVY = "Widgets are blue.", "Widgets are round.", "Widgets are heavy."
WHY = "Why does it matter?"
ALPHA = f"# Alpha\n\n> Raw: [one](../raw/one.md)\n\n{BLUE} {ROUND}\n{WHY}\n\n{HEAVY}\n"
FOLLOW_UP = "<left_out>"
"""Found only in the prompt that asks again about sentences."""


def an_llm(**options: Any) -> FakeLLM:
    options.setdefault("claims", {"# Alpha": [(claim, claim) for claim in (BLUE, ROUND, HEAVY)]})
    return FakeLLM(**options)


def run(wiki: Path, out: Path, llm: FakeLLM) -> dict[str, Any]:
    """The only Article's result."""
    evaluate(wiki, providers=providers_with(llm), output_dir=out)
    [article] = json.loads((out / "findings.json").read_text(encoding="utf-8"))["articles"]
    return article


def a_wiki(make_wiki: MakeWiki, article: str = ALPHA) -> Path:
    return make_wiki({"wiki/alpha.md": article, "raw/one.md": RAW})


def extraction_prompts(llm: FakeLLM) -> list[str]:
    return [prompt for prompt in llm.prompts if "<article>\n" in prompt]


def claims_of(article: dict[str, Any]) -> list[tuple[str, int]]:
    claims = [judged["claim"] for judged in article["claims"]]
    return [(claim["text"], claim["location"]["line"]) for claim in claims]


def test_an_article_takes_one_extraction_call_when_every_sentence_is_answered(
    make_wiki: MakeWiki, tmp_path: Path
) -> None:
    llm = an_llm()

    article = run(a_wiki(make_wiki), tmp_path / "out", llm)

    assert len(extraction_prompts(llm)) == 1
    assert claims_of(article) == [(BLUE, 5), (ROUND, 5), (HEAVY, 8)]
    assert article["unchecked_sentences"] == []
    nothing = [{"text": WHY, "location": {"path": "wiki/alpha.md", "line": 6}}]
    assert article["sentences_with_nothing_to_check"] == nothing


def test_a_sentence_the_follow_up_recovers_is_judged_as_usual(
    make_wiki: MakeWiki, tmp_path: Path
) -> None:
    llm = an_llm(
        skipped=(BLUE, HEAVY), verdicts={(BLUE, "# One"): (CONTRADICTED, "They are green.")}
    )
    wiki = make_wiki({"wiki/alpha.md": ALPHA, "raw/one.md": "# One\n\nWidgets are green.\n"})

    article = run(wiki, tmp_path / "out", llm)

    _, follow_up = extraction_prompts(llm)
    assert sentences_asked(follow_up, first=False) == {1: f"{BLUE}\n", 4: HEAVY}
    assert claims_of(article) == [(BLUE, 5), (ROUND, 5), (HEAVY, 8)]
    assert article["unchecked_sentences"] == []
    assert article["faithfulness_score"] == pytest.approx(2 / 3)


def test_a_sentence_still_left_out_is_listed_as_unchecked(
    make_wiki: MakeWiki, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    out = tmp_path / "out"
    llm = an_llm(skipped=(BLUE,), ignored=(HEAVY,))

    status = main(
        ["eval", str(a_wiki(make_wiki)), "-o", str(out), "--yes"],
        make_providers=lambda _: providers_with(llm),
    )

    assert status == 0
    assert len(extraction_prompts(llm)) == 2
    [article] = json.loads((out / "findings.json").read_text(encoding="utf-8"))["articles"]
    unchecked = [{"text": HEAVY, "location": {"path": "wiki/alpha.md", "line": 8}}]
    assert article["unchecked_sentences"] == unchecked
    assert claims_of(article) == [(BLUE, 5), (ROUND, 5)]
    report = (out / "report.md").read_text(encoding="utf-8")
    assert "- Unchecked Sentences: 1\n- Sentences with nothing to check: 1\n" in report
    assert "| wiki/alpha.md | 100% | 2 | 2 | 0 | 1 |" in report
    listed = report.split("## Unchecked Sentences\n")[1].split("\n## ")[0]
    assert f"- `wiki/alpha.md` (line 8): {HEAVY}\n" in f"{listed}\n"
    assert WHY not in listed
    assert "1 Unchecked Sentence. The report lists it.\n" in capsys.readouterr().out


def test_the_report_lists_sentences_with_nothing_to_check_that_hold_a_detail(
    make_wiki: MakeWiki, tmp_path: Path
) -> None:
    """The LLM may be wrong that they assert nothing, so a reader has to see them."""
    limit = "The limit is not 5 MB of `heap`."
    llm = an_llm(claims={"# Alpha": [(HEAVY, HEAVY)]})

    article = run(
        a_wiki(make_wiki, f"{ALPHA.replace(BLUE, limit).replace(ROUND, '')}\n- [Part 2](b.md)\n"),
        tmp_path,
        llm,
    )

    assert len(extraction_prompts(llm)) == 1, "it is not asked about again"
    nothing = [each["text"] for each in article["sentences_with_nothing_to_check"]]
    assert nothing == [limit, WHY, "[Part 2](b.md)"]
    report = (tmp_path / "report.md").read_text(encoding="utf-8")
    listed = report.split("## Nothing to check, but with details\n")[1].split("\n## ")[0]
    assert f"- `wiki/alpha.md` (line 5): {limit}\n  - Holds: 5, `heap`, not" in listed
    assert WHY not in listed
    assert "Part 2" not in listed, "a link by itself cannot assert anything"


class UndecidedLLM(FakeLLM):
    """Says about every sentence that there is something to check, also when it gives no claim, and
    answers about one that the Article does not have."""

    def _extracted(self, prompt: str, *, first: bool) -> dict[str, Any]:
        answer = super()._extracted(prompt, first=first)
        for sentence in answer["sentences"]:
            sentence["nothing_to_check"] = False
        answer["sentences"].append({"number": 99, "nothing_to_check": True, "claims": []})
        return answer


def test_a_sentence_answered_with_neither_claims_nor_a_reason_is_unchecked(
    make_wiki: MakeWiki, tmp_path: Path
) -> None:
    llm = UndecidedLLM(claims={"# Alpha": [(claim, claim) for claim in (BLUE, ROUND, HEAVY)]})

    article = run(a_wiki(make_wiki), tmp_path / "out", llm)

    assert len(extraction_prompts(llm)) == 2
    assert [each["text"] for each in article["unchecked_sentences"]] == [WHY]
    assert article["sentences_with_nothing_to_check"] == []


def test_a_broken_answer_to_the_follow_up_keeps_the_claims_of_the_first(
    make_wiki: MakeWiki, tmp_path: Path
) -> None:
    llm = an_llm(skipped=(HEAVY,), broken={(FOLLOW_UP,): NotJudgedReason.CUT_OFF_ANSWER})

    article = run(a_wiki(make_wiki), tmp_path / "out", llm)

    assert claims_of(article) == [(BLUE, 5), (ROUND, 5)]
    assert [each["text"] for each in article["unchecked_sentences"]] == [HEAVY]


def test_a_run_interrupted_in_the_follow_up_keeps_the_first_answer(
    make_wiki: MakeWiki, tmp_path: Path
) -> None:
    wiki = a_wiki(make_wiki)
    options: dict[str, Any] = {"skipped": (BLUE,), "ignored": (HEAVY,)}
    whole = run(wiki, tmp_path / "whole", an_llm(**options))
    for fail_after in range(4):
        first, second = an_llm(fail_after=fail_after, **options), an_llm(**options)
        with pytest.raises(InterruptedRunError):
            run(wiki, tmp_path / "resumed", first)

        assert run(wiki, tmp_path / "resumed", second) == whole
        assert not set(first.prompts) & set(second.prompts)
        assert first.calls + second.calls == 4


EVERYWHERE = """# Alpha

> Raw: [one](../raw/one.md)

## A heading

Widgets are blue. <!-- A note. -->

> **Status: Disputed**
> One says blue. Two
> says green.

> Quoted text counts.

1. Items count.

    So does what follows in them.

Notes do too.[^1] <br>

```
Code does not.
```

    Nor does this.

| Row | Kind |
| --- | --- |
| Rows | not numbered |

[^1]: A note counts.
"""


def test_accounts_for_disputed_and_quoted_text_lists_and_notes(
    make_wiki: MakeWiki, tmp_path: Path
) -> None:
    out = tmp_path / "out"
    llm = an_llm(claims={"# Alpha": [("Rows are not numbered.", "| Rows | not numbered |")]})

    article = run(a_wiki(make_wiki, EVERYWHERE), out, llm)

    nothing = article["sentences_with_nothing_to_check"]
    assert [(each["text"], each["location"]["line"]) for each in nothing] == [
        ("Widgets are blue.", 7),
        ("One says blue.", 10),
        ("Two\n> says green.", 10),
        ("Quoted text counts.", 13),
        ("Items count.", 15),
        ("So does what follows in them.", 17),
        ("Notes do too.[^1] <br>", 19),
        ("A note counts.", 31),
    ]
    assert claims_of(article) == [("Rows are not numbered.", 29)], "tables are still extracted"
    not_measured = (out / "report.md").read_text(encoding="utf-8").split("## Not measured\n")[1]
    assert "a table row that was skipped is not listed" in not_measured
