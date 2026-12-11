"""`bench` through the application entry point, with an LLM scripted to catch known faults."""

import json
import re
from collections import Counter
from collections.abc import Callable
from pathlib import Path
from typing import Any

import pytest
from conftest import MakeWiki, tree_hash
from fakes import CONTRADICTED, NOT_FOUND, SUPPORTED, FakeLLM

from llm_wiki_eval.checks import Estimate
from llm_wiki_eval.cli import CheckError, bench, main
from llm_wiki_eval.core import Providers, RetrievalMode

ALPHA = """# Alpha press

> Sources: Example, 2026-01-01
> Raw: [one](../../raw/press/one.md); [two](../../raw/press/two.md)
> Updated: 2026-01-03

## Overview

The press weighs 4,200 kilos. The frame is made of steel. Operators can load
paper by hand.

The lid is painted green.

> **Status: Disputed**
> One says green. Two says grey.

## Output

The press prints 3.5 sheets a second. The trays are emptied weekly.
"""

BETA = """# Beta press

> Raw: [one](../../raw/press/one.md); [two](../../raw/press/two.md)

The motor was replaced on 2025-06-14. Its belts are not waterproof.

The handle is made of oak.

> **Status: Disputed**
> One says oak. Two says pine.

Apprentices must wear gloves.
"""

UNLINKED = "# Gamma press\n\nThe gamma press is 9,900 years old.\n"

ONE = """# One

The press weighs 4,200 kilos, has a steel frame, a green lid and an oak handle. Paper is loaded by
hand. It prints 3.5 sheets a second. The motor was replaced on 2025-06-14. Belts not waterproof.
Trays are emptied weekly. Apprentices wear gloves.
"""
TWO = "# Two\n\nThe lid is grey and the handle is pine.\n"

FILES = {
    "wiki/press/alpha.md": ALPHA,
    "wiki/press/beta.md": BETA,
    "wiki/press/gamma.md": UNLINKED,
    "raw/press/one.md": ONE,
    "raw/press/two.md": TWO,
}
DISPUTED = ("The lid is painted green.", "The handle is made of oak.")


def article_in(prompt: str) -> str:
    """The Article an extraction prompt holds."""
    return prompt.split("<article>\n")[1].split("\n</article>")[0]


class SentenceLLM(FakeLLM):
    """Takes every sentence of an Article's prose for a Claim, as an extractor would.

    Judging: Raw Source two backs up nothing and contradicts the disputed sentences; Raw Source one
    supports every Claim but those holding a text in `wrong`.
    """

    def __init__(self, wrong: tuple[str, ...] = (), name: str = "fake-llm") -> None:
        super().__init__(name=name)
        self.wrong = wrong

    def _claims(self, prompt: str) -> list[dict[str, str]]:
        article = article_in(prompt)
        prose = [block for block in article.split("\n\n") if not block.startswith(("#", ">"))]
        sentences = [
            sentence for block in prose for sentence in re.split(r"(?<=\.)\s+", block.strip())
        ]
        return [{"claim": sentence, "article_quote": sentence} for sentence in sentences]

    def _verdict(self, prompt: str) -> dict[str, Any]:
        if "handle is pine" in prompt:
            disputed = any(sentence in prompt for sentence in DISPUTED)
            answer = CONTRADICTED if disputed else NOT_FOUND
            return {"verdict": answer, "reason": "Two."}
        if any(text in prompt for text in self.wrong):
            return {"verdict": CONTRADICTED, "reason": "One says otherwise."}
        return {"verdict": SUPPORTED}


def read(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def answer_key(out: Path) -> list[dict[str, Any]]:
    return read(out / "answer-key.json")["faults"]


def run(
    wiki: Path,
    out: Path,
    llm: FakeLLM | None = None,
    *,
    seed: int = 7,
    retrieval: tuple[RetrievalMode, ...] = (RetrievalMode.KEYWORD,),
) -> dict[str, Any]:
    bench(
        wiki,
        providers=Providers(llm or SentenceLLM()),
        output_dir=out,
        seed=seed,
        faults_per_type=2,
        retrieval=retrieval,
    )
    return read(out / "bench.json")


def planted(out: Path, fault_type: str) -> list[dict[str, Any]]:
    return [fault for fault in answer_key(out) if fault["type"] == fault_type]


def test_plants_every_fault_type_in_linked_articles_and_leaves_the_wiki_untouched(
    make_wiki: MakeWiki, tmp_path: Path
) -> None:
    wiki = make_wiki(FILES)
    before = tree_hash(wiki)
    out = tmp_path / "out"

    run(wiki, out)

    assert tree_hash(wiki) == before
    key = answer_key(out)
    assert Counter(fault["type"] for fault in key) == {
        "swapped_literal": 2,
        "invented_claim": 2,
        "negated_claim": 2,
        "removed_disputed_block": 2,
    }
    assert {fault["location"]["path"] for fault in key} <= {
        "wiki/press/alpha.md",
        "wiki/press/beta.md",
    }


def test_the_answer_key_gives_each_fault_as_it_stands_in_the_judged_copy(
    make_wiki: MakeWiki, tmp_path: Path
) -> None:
    out = tmp_path / "out"
    llm = SentenceLLM()

    run(make_wiki(FILES), out, llm)

    corrupted: dict[str, str] = {}
    for prompt in llm.prompts:
        if "<article>" in prompt:
            text = article_in(prompt)
            title = text.splitlines()[0].removeprefix("# ").split()[0].lower()
            corrupted.setdefault(f"wiki/press/{title}.md", text)
    for fault in answer_key(out):
        text = corrupted[fault["location"]["path"]]
        lines = text.splitlines()
        line = lines[int(fault["location"]["line"]) - 1]
        start, end = fault["span"]
        if fault["type"] == "removed_disputed_block":
            assert line in DISPUTED
            assert text[start:end] == line
            assert fault["original"].startswith("> **Status: Disputed**")
            assert fault["original"] not in text
        else:
            assert fault["planted"] in line
            assert text[start:end] == fault["planted"]
            assert fault["planted"] != fault["original"]


def test_planting_is_deterministic_for_a_seed(make_wiki: MakeWiki, tmp_path: Path) -> None:
    wiki = make_wiki(FILES)

    for name, seed in (("first", 7), ("again", 7), ("other", 8)):
        run(wiki, tmp_path / name, seed=seed)

    assert answer_key(tmp_path / "first") == answer_key(tmp_path / "again")
    assert answer_key(tmp_path / "first") != answer_key(tmp_path / "other")


def test_scores_a_known_subset_of_caught_faults_exactly(
    make_wiki: MakeWiki, tmp_path: Path
) -> None:
    """Caught: both swaps (by the literal check), one by the judge too; one of two inventions; no
    negation; both removed blocks. One false alarm, on a sound sentence, in either copy."""
    wiki = make_wiki(FILES)
    run(wiki, tmp_path / "dry")
    swaps = planted(tmp_path / "dry", "swapped_literal")
    inventions = planted(tmp_path / "dry", "invented_claim")
    sound = "Apprentices must wear gloves."
    assert not any("Apprentices" in fault["sentence"] for fault in answer_key(tmp_path / "dry"))

    results = run(
        wiki,
        tmp_path / "out",
        SentenceLLM(wrong=(swaps[0]["planted"], inventions[0]["planted"], sound)),
    )

    [scored] = results["runs"]
    assert scored["retrieval"] == "keyword"
    scores = scored["scores"]
    assert scores["swapped_literal"] == {
        "planted": 2,
        "caught": 2,
        "recall": 1.0,
        "matching_findings": 3,
        "false_alarms": 1,
        "precision": 0.75,
        "caught_by": {"literal_not_in_raw": 2, "unsupported_claim": 1},
        "missed": [],
    }
    assert scores["invented_claim"] == {
        "planted": 2,
        "caught": 1,
        "recall": 0.5,
        "matching_findings": 1,
        "false_alarms": 1,
        "precision": 0.5,
        "caught_by": {"unsupported_claim": 1},
        "missed": [inventions[1]["id"]],
    }
    assert (scores["negated_claim"]["recall"], scores["negated_claim"]["precision"]) == (0.0, 0.0)
    assert scores["removed_disputed_block"]["recall"] == 1.0
    assert scores["removed_disputed_block"]["precision"] == 1.0
    assert scored["clean"]["false_alarms"] == {"unsupported_claim": 1}
    assert scored["clean"]["claims"] == 10
    assert scored["clean"]["flagged_claims"] == 1


def test_a_finding_next_to_a_fault_but_not_on_it_does_not_catch_it(
    make_wiki: MakeWiki, tmp_path: Path
) -> None:
    """Both sentences are on one line, as compiled Articles often write whole paragraphs."""
    wiki = make_wiki(
        {
            "wiki/a.md": "# A\n\n> Raw: [o](../raw/o.md)\n\nIt opened early. The gate is red.\n",
            "raw/o.md": "# O\n\nAn early opening, and a red gate.\n",
        }
    )

    results = run(wiki, tmp_path / "out", SentenceLLM(wrong=("It opened early.",)))

    [scored] = results["runs"]
    assert planted(tmp_path / "out", "negated_claim")[0]["planted"] == "is not"
    assert scored["scores"]["negated_claim"]["caught"] == 0
    assert scored["scores"]["negated_claim"]["false_alarms"] == 1


def test_types_with_nowhere_to_go_are_planted_less_and_have_no_score(
    make_wiki: MakeWiki, tmp_path: Path
) -> None:
    wiki = make_wiki(
        {
            "wiki/a.md": "# A\n\n> Raw: [o](../raw/o.md)\n\nThe gate is red.\n",
            "raw/o.md": "# O\n\nThe gate is red.\n",
        }
    )

    [scored] = run(wiki, tmp_path / "out")["runs"]

    removed = scored["scores"]["removed_disputed_block"]
    assert (removed["planted"], removed["recall"], removed["precision"]) == (0, None, None)


def test_refuses_a_wiki_with_nowhere_to_plant(make_wiki: MakeWiki, tmp_path: Path) -> None:
    wiki = make_wiki({"wiki/gamma.md": UNLINKED, "raw/one.md": ONE})

    with pytest.raises(CheckError, match="nowhere to plant"):
        run(wiki, tmp_path / "out")


def test_refuses_to_write_inside_the_wiki(make_wiki: MakeWiki) -> None:
    wiki = make_wiki(FILES)

    with pytest.raises(CheckError, match="inside the Wiki"):
        run(wiki, wiki / "out")


def test_compares_retrieval_with_full_context_on_the_same_faults(
    make_wiki: MakeWiki, tmp_path: Path
) -> None:
    results = run(
        make_wiki(FILES),
        tmp_path / "out",
        retrieval=(RetrievalMode.KEYWORD, RetrievalMode.FULL_CONTEXT),
    )

    assert [scored["retrieval"] for scored in results["runs"]] == ["keyword", "full_context"]
    for scored in results["runs"]:
        assert scored["usage"]["llm_calls"] > 0
        for copy in ("corrupted", "clean"):
            findings = read(tmp_path / "out" / scored["retrieval"] / copy / "findings.json")
            assert findings["retrieval"] == scored["retrieval"]


def test_leaves_nothing_in_the_user_cache(
    make_wiki: MakeWiki, tmp_path: Path, cache_dir: Path
) -> None:
    run(make_wiki(FILES), tmp_path / "out")

    assert not cache_dir.exists()


def command(
    wiki: Path, out: Path, *options: str, ask: Callable[[str], bool] | None = None
) -> tuple[int, list[str], SentenceLLM]:
    models: list[str] = []
    llm = SentenceLLM()

    def make_providers(model: str) -> Providers:
        models.append(model)
        llm.name = model
        return Providers(llm)

    def never_asked(question: str) -> bool:
        raise AssertionError(f"asked {question!r}")

    argv = ["bench", str(wiki), "-o", str(out), "--faults-per-type", "2", *options]
    return main(argv, make_providers=make_providers, ask=ask or never_asked), models, llm


def test_command_prints_a_row_per_fault_type_and_judges_with_the_given_model(
    make_wiki: MakeWiki, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    out = tmp_path / "out"

    status, models, _ = command(
        make_wiki(FILES), out, "--yes", "--model", "claude-sonnet-5-5", "--retrieval", "both"
    )

    printed = capsys.readouterr().out
    assert status == 0
    assert models == ["claude-sonnet-5-5"]
    assert read(out / "bench.json")["model"] == "claude-sonnet-5-5"
    assert len(read(out / "bench.json")["runs"]) == 2
    assert len(re.findall(r"^\s*removed Disputed block +2 +2 +100% +100%", printed, re.M)) == 2
    assert str(out / "bench.json") in printed


def test_command_dry_run_makes_no_llm_call_and_writes_nothing(
    make_wiki: MakeWiki, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    status, _, llm = command(make_wiki(FILES), tmp_path / "out", "--dry-run")

    assert status == 0
    assert llm.calls == 0
    assert not (tmp_path / "out").exists()
    assert "Articles:  4" in capsys.readouterr().out  # two linked Articles in each of two copies


def test_command_judges_nothing_when_the_estimate_is_declined(
    make_wiki: MakeWiki, tmp_path: Path
) -> None:
    status, _, llm = command(make_wiki(FILES), tmp_path / "out", ask=lambda _: False)

    assert status == 1
    assert llm.calls == 0


def test_the_estimate_covers_every_retrieval_mode(make_wiki: MakeWiki, tmp_path: Path) -> None:
    wiki = make_wiki(FILES)
    estimates: list[Estimate] = []

    def decline(estimate: Estimate) -> bool:
        estimates.append(estimate)
        return False

    for modes in ((RetrievalMode.KEYWORD,), (RetrievalMode.KEYWORD, RetrievalMode.FULL_CONTEXT)):
        bench(
            wiki,
            providers=Providers(FakeLLM()),
            output_dir=tmp_path / "out",
            retrieval=modes,
            confirm=decline,
        )

    assert estimates[1].articles == 2 * estimates[0].articles
