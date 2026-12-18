"""`bench` through the application entry point, with an LLM scripted to catch known faults."""

import json
import os
import re
import subprocess
import sys
from collections import Counter
from collections.abc import Callable
from pathlib import Path
from typing import Any

import pytest
from conftest import MakeWiki, recorded_run, tree_hash
from fakes import (
    CONTRADICTED,
    NOT_FOUND,
    SUPPORTED,
    FakeBaseline,
    FakeEmbedder,
    FakeLLM,
    InterruptedRunError,
    providers_with,
)

import llm_wiki_eval
from llm_wiki_eval.bench import Baseline
from llm_wiki_eval.checks import Estimate
from llm_wiki_eval.cli import CheckError, bench, main
from llm_wiki_eval.core import BrokenAnswerError, NotJudgedReason, Providers, RetrievalMode
from llm_wiki_eval.wiki import Layout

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
    """The Article an extraction prompt holds, without the numbers of its sentences."""
    return re.sub(r"<s\d+>", "", prompt.split("<article>\n")[1].split("\n</article>")[0])


class SentenceLLM(FakeLLM):
    """Takes every sentence of an Article's prose for a Claim, as an extractor would.

    Judging: Raw Source two backs up nothing and contradicts Claims holding a text in
    `disputed`; Raw Source one supports every Claim but those holding a text in `wrong`.
    """

    def __init__(
        self,
        wrong: tuple[str, ...] = (),
        disputed: tuple[str, ...] = DISPUTED,
        extracted: dict[str, list[tuple[str, str]]] | None = None,
    ) -> None:
        super().__init__()
        self.wrong = wrong
        self.disputed = disputed
        self.extracted = extracted or {}
        """Sentence -> its (claim, article_quote) pairs, instead of the sentence itself."""

    def _claims(self, prompt: str) -> list[dict[str, Any]]:
        article = article_in(prompt)
        prose = [
            block.removeprefix("- ")
            for block in article.split("\n\n")
            if not block.startswith(("#", ">"))
        ]
        sentences = [
            sentence for block in prose for sentence in re.split(r"(?<=\.)\s+", block.strip())
        ]
        return [
            {"claim": claim, "article_quote": quote, "comparative": False}
            for sentence in sentences
            for claim, quote in self.extracted.get(sentence, [(sentence, sentence)])
        ]

    def _verdict(self, prompt: str) -> dict[str, Any]:
        if "handle is pine" in prompt:
            disputed = any(sentence in prompt for sentence in self.disputed)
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
    seeds: tuple[int, ...] = (7,),
    retrieval: tuple[RetrievalMode, ...] = (RetrievalMode.HYBRID,),
    baseline: Baseline | None = None,
) -> dict[str, Any]:
    bench(
        wiki,
        providers=providers_with(llm or SentenceLLM()),
        output_dir=out,
        seeds=seeds,
        faults_per_type=2,
        retrieval=retrieval,
        baseline=baseline,
    )
    return read(out / "bench.json")


def planted(out: Path, fault_type: str) -> list[dict[str, Any]]:
    return [fault for fault in answer_key(out) if fault["type"] == fault_type]


def test_plants_faults_in_linked_articles_and_leaves_the_wiki_untouched(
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
    }
    assert {fault["location"]["path"] for fault in key} <= {
        "wiki/press/alpha.md",
        "wiki/press/beta.md",
    }


def test_the_answer_key_gives_each_fault_as_the_evaluator_reads_it(
    make_wiki: MakeWiki, tmp_path: Path
) -> None:
    out = tmp_path / "out"

    run(make_wiki(FILES), out)

    judged = {
        (claim["claim"]["location"]["path"], claim["claim"]["text"]): claim["claim"]["location"]
        for article in read(out / "hybrid" / "corrupted" / "findings.json")["articles"]
        for claim in article["claims"]
    }
    for fault in answer_key(out):
        assert judged[fault["location"]["path"], fault["sentence"]] == fault["location"]
        assert fault["planted"] in fault["sentence"]
        assert fault["planted"] != fault["original"]


def test_all_outputs_say_which_version_wrote_them_and_when(
    make_wiki: MakeWiki, tmp_path: Path
) -> None:
    out = tmp_path / "out"

    with recorded_run() as recorded:
        results = run(make_wiki(FILES), out, baseline=FakeBaseline())

    key = read(out / "answer-key.json")
    assert (results["schema_version"], key["schema_version"]) == (3, 3)
    recorded.is_in(results)
    assert key["produced_by"] == results["produced_by"]
    for copy in ("clean", "corrupted"):
        folder = out / "hybrid" / copy
        findings = read(folder / "findings.json")
        assert findings["produced_by"] == results["produced_by"]
        recorded.is_in(findings, (folder / "report.md").read_text(encoding="utf-8"))


def test_planting_is_deterministic_for_a_seed(make_wiki: MakeWiki, tmp_path: Path) -> None:
    wiki = make_wiki(FILES)

    for name, seed in (("first", 7), ("again", 7), ("other", 8)):
        run(wiki, tmp_path / name, seeds=(seed,))

    assert answer_key(tmp_path / "first") == answer_key(tmp_path / "again")
    assert answer_key(tmp_path / "first") != answer_key(tmp_path / "other")


def test_several_seeds_share_one_judging_of_the_unmodified_copy(
    make_wiki: MakeWiki, tmp_path: Path
) -> None:
    wiki = make_wiki(FILES)
    out, llm = tmp_path / "out", SentenceLLM()

    results = run(wiki, out, llm, seeds=(7, 8))

    extracted = [article_in(prompt) for prompt in llm.prompts if "<article>\n" in prompt]
    assert len(extracted) == 6  # two linked Articles in each of three copies
    assert sum(text.strip() == ALPHA.strip() for text in extracted) == 1
    assert results["seeds"] == [7, 8]
    [scored] = results["runs"]
    assert scored["clean"]["claims"] == 10
    assert scored["scores"]["swapped_literal"]["planted"] == 4
    for copy in ("clean", "seed-7/corrupted", "seed-8/corrupted"):
        assert (out / "hybrid" / copy / "report.md").is_file()


def test_several_seeds_plant_what_each_plants_alone(make_wiki: MakeWiki, tmp_path: Path) -> None:
    wiki = make_wiki(FILES)

    def without_ids(out: Path) -> list[dict[str, Any]]:
        return [{**fault, "id": None} for fault in answer_key(out)]

    run(wiki, tmp_path / "7", seeds=(7,))
    run(wiki, tmp_path / "8", seeds=(8,))
    run(wiki, tmp_path / "both", seeds=(7, 8))

    assert without_ids(tmp_path / "both") == [
        *without_ids(tmp_path / "7"),
        *without_ids(tmp_path / "8"),
    ]
    ids = [fault["id"] for fault in answer_key(tmp_path / "both")]
    assert ids == list(range(1, len(ids) + 1))


def test_a_finding_catches_only_a_fault_of_its_own_seed(
    make_wiki: MakeWiki, tmp_path: Path
) -> None:
    """Seeds 7 and 8 both invent claims in the same Articles; the judge rejects one of them."""
    wiki = make_wiki(FILES)
    run(wiki, tmp_path / "dry", seeds=(7, 8))
    target = planted(tmp_path / "dry", "invented_claim")[0]

    results = run(wiki, tmp_path / "out", SentenceLLM(wrong=(target["planted"],)), seeds=(7, 8))

    caught = [
        outcome["fault"]
        for outcome in results["runs"][0]["faults"]
        if "unsupported_claim" in outcome["caught_by"]
    ]
    assert caught == [target]


def test_records_the_outcome_of_every_planted_fault(make_wiki: MakeWiki, tmp_path: Path) -> None:
    out = tmp_path / "out"

    [scored] = run(make_wiki(FILES), out, seeds=(7, 8))["runs"]

    outcomes = scored["faults"]
    assert [outcome["fault"] for outcome in outcomes] == answer_key(out)
    assert {outcome["fault"]["seed"] for outcome in outcomes} == {7, 8}
    for outcome in outcomes:
        assert bool(outcome["caught_by"]) == (outcome["lost_at"] is None)
    missed = [fault for score in scored["scores"].values() for fault in score["missed"]]
    assert sorted(missed) == [
        outcome["fault"]["id"] for outcome in outcomes if not outcome["caught_by"]
    ]


def one_fault(make_wiki: MakeWiki, tmp_path: Path, sentence: str, fault_type: str) -> Any:
    """A Wiki of one sentence, and the fault of this type that is planted in it."""
    wiki = make_wiki(
        {
            "wiki/a.md": f"# A\n\n> Raw: [o](../raw/o.md)\n\n{sentence}\n",
            "raw/o.md": f"# O\n\n{sentence}\n",
        }
    )
    run(wiki, tmp_path / "dry")
    [fault] = planted(tmp_path / "dry", fault_type)
    return wiki, fault


SWAPPED = ("Call `wait(4200)` to pause the press.", "swapped_literal")
SWAPPED_NUMBER = ("Call `wait(12)` to pause the press.", "swapped_literal")
SWAPPED_DATE = ("Call `since(2025-06-14)` to sort the press.", "swapped_literal")
INVENTED = ("Pass a name.", "invented_claim")
NOT_ADDED = ("The press is green and weighs much.", "negated_claim")
NOT_REMOVED = ("The belts are not waterproof and weigh little.", "negated_claim")


@pytest.mark.parametrize(
    ("planting", "extracted", "lost_at"),
    [
        (SWAPPED, [], "no_claim"),
        (INVENTED, [], "no_claim"),
        (NOT_ADDED, [], "no_claim"),
        (SWAPPED, [("The press can be paused.", "pause the press")], "detail_left_out"),
        (NOT_ADDED, [("The press weighs much.", "weighs much")], "detail_left_out"),
        (NOT_REMOVED, [("The belts weigh little.", "weigh little")], "detail_left_out"),
        (NOT_REMOVED, [("The belts are not waterproof.", "SENTENCE")], "detail_left_out"),
        (SWAPPED, [("SENTENCE", "SENTENCE")], "judge_accepted"),
        # Seed 7 plants 73.
        (SWAPPED_NUMBER, [("It pauses for seventy-three.", "SENTENCE")], "judge_accepted"),
        (INVENTED, [("SENTENCE", "SENTENCE")], "judge_accepted"),
        (NOT_ADDED, [("The press isn't green.", "The press")], "judge_accepted"),
        (NOT_REMOVED, [("The belts are waterproof.", "SENTENCE")], "judge_accepted"),
        # Maybe the planted date in other words.
        (SWAPPED_DATE, [("The press is sorted from a day in 2025.", "SENTENCE")], "unclear"),
        # The quote covers the missing "not", but the Claim is about something else in it.
        (NOT_REMOVED, [("The belts weigh little.", "SENTENCE")], "unclear"),
        # No such quote in the Article, so the Claim may or may not be from the sentence.
        (NOT_ADDED, [("The press is green.", "It is all green.")], "unclear"),
        # "Not green" in other words, which only an LLM could tell.
        (NOT_ADDED, [("The press fails to be green.", "The press")], "unclear"),
        (INVENTED, [("Someone did something.", "a name. SENTENCE")], "unclear"),
    ],
)
def test_tells_where_a_missed_fault_was_lost(
    make_wiki: MakeWiki,
    tmp_path: Path,
    planting: tuple[str, str],
    extracted: list[tuple[str, str]],
    lost_at: str,
) -> None:
    wiki, fault = one_fault(make_wiki, tmp_path, *planting)
    sentence = fault["sentence"]
    claims = [
        (claim.replace("SENTENCE", sentence), quote.replace("SENTENCE", sentence))
        for claim, quote in extracted
    ]

    results = run(wiki, tmp_path / "out", SentenceLLM(extracted={sentence: claims}))

    [outcome] = [each for each in results["runs"][0]["faults"] if each["fault"] == fault]
    assert (outcome["caught_by"], outcome["lost_at"]) == ([], lost_at)


SWAPPED_AND_MORE = ("Call `wait(4200)` to pause the press, which is red.", "swapped_literal")


@pytest.mark.parametrize(
    ("planting", "claim", "caught_by", "lost_at"),
    [
        (SWAPPED_AND_MORE, "The press is red.", [], "detail_left_out"),
        (SWAPPED_AND_MORE, "The press pauses on `wait(PLANTED)`.", ["unsupported_claim"], None),
        (NOT_REMOVED, "The belts weigh little.", [], "unclear"),
        # The whole sentence was planted, so every Claim from it is about the fault.
        (INVENTED, "Someone did something.", ["unsupported_claim"], None),
    ],
)
def test_a_claim_without_a_verbatim_quote_catches_only_a_fault_it_holds(
    make_wiki: MakeWiki,
    tmp_path: Path,
    planting: tuple[str, str],
    claim: str,
    caught_by: list[str],
    lost_at: str | None,
) -> None:
    """Its quote is the whole sentence, which says less about where the Claim is from."""
    wiki, fault = one_fault(make_wiki, tmp_path, *planting)
    claim = claim.replace("PLANTED", fault["planted"])
    llm = SentenceLLM(wrong=(claim,), extracted={fault["sentence"]: [(claim, "not in there")]})
    llm.misquoted = {claim: fault["sentence"]}

    results = run(wiki, tmp_path / "out", llm)

    [scored] = results["runs"]
    [outcome] = [each for each in scored["faults"] if each["fault"] == fault]
    assert (outcome["caught_by"], outcome["lost_at"]) == (caught_by, lost_at)
    score = scored["scores"][fault["type"]]
    assert (score["matching_findings"], score["false_alarms"]) == (len(caught_by), 0)
    judged = [
        each["claim"]
        for article in read(tmp_path / "out" / "hybrid" / "corrupted" / "findings.json")["articles"]
        for each in article["claims"]
    ]
    assert [each["text"] for each in judged if each["sentence_quoted_instead"]] == [claim]


@pytest.mark.parametrize("judging", [False, True], ids=["extraction", "judging"])
def test_a_fault_in_text_that_was_not_judged_is_not_caught(
    make_wiki: MakeWiki, tmp_path: Path, judging: bool
) -> None:
    """The judge would have rejected every Claim that holds it."""
    wiki, fault = one_fault(make_wiki, tmp_path, *INVENTED)
    sentence = fault["sentence"]
    llm = SentenceLLM(wrong=(fault["planted"],), extracted={sentence: [(sentence, sentence)]})
    llm.broken = {(sentence, "# O" if judging else "<article>"): NotJudgedReason.CUT_OFF_ANSWER}

    results = run(wiki, tmp_path / "out", llm)

    [scored] = results["runs"]
    [outcome] = [each for each in scored["faults"] if each["fault"] == fault]
    assert (outcome["caught_by"], outcome["lost_at"]) == ([], "not_judged")
    assert scored["scores"]["invented_claim"]["caught"] == 0


def test_a_broken_answer_to_the_baseline_leaves_the_sentence_without_a_score(
    make_wiki: MakeWiki, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    """With an answer, every sentence would be flagged."""
    broken = BrokenAnswerError(NotJudgedReason.REFUSED_ANSWER)
    out = tmp_path / "out"

    main(
        ["bench", str(make_wiki(FILES)), "-o", str(out), "--yes", "--faults-per-type", "2"],
        make_providers=lambda _: providers_with(SentenceLLM()),
        make_baseline=lambda _: FakeBaseline(score=0.0, error=broken),
    )

    baseline = read(out / "bench.json")["runs"][0]["baseline"]
    assert baseline["clean"] == {
        "sentences": 0,
        "flagged_sentences": 0,
        "false_alarm_rate": None,
    }
    # Eight in the unmodified copy, and the two inventions of the other one besides.
    assert baseline["sentences_not_scored"] == 18
    printed = capsys.readouterr().out
    assert "Fake: 0 of 0 sentences flagged (n/a)" in printed
    assert "Fake gave no score for 18 sentences. A Planted Fault in one counts as missed" in printed


@pytest.mark.parametrize("seeds", [(), (7, 7)])
def test_refuses_no_seed_and_repeated_seeds(
    make_wiki: MakeWiki, tmp_path: Path, seeds: tuple[int, ...]
) -> None:
    with pytest.raises(CheckError, match="seed"):
        run(make_wiki(FILES), tmp_path / "out", seeds=seeds)


def test_scores_a_known_subset_of_caught_faults_exactly(
    make_wiki: MakeWiki, tmp_path: Path
) -> None:
    """Caught: one of two swaps; one of two inventions; no negation. One false alarm, on a sound
    sentence, in either copy."""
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
    assert scored["retrieval"] == "hybrid"
    scores = scored["scores"]
    assert scores["swapped_literal"] == {
        "planted": 2,
        "caught": 1,
        "recall": 0.5,
        "matching_findings": 1,
        "false_alarms": 1,
        "precision": 0.5,
        "caught_by": {"unsupported_claim": 1},
        "missed": [swaps[1]["id"]],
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

    swapped = scored["scores"]["swapped_literal"]
    assert (swapped["planted"], swapped["recall"], swapped["precision"]) == (0, None, None)


def one_article(make_wiki: MakeWiki, body: str, raw: str = "Nothing.") -> Path:
    links = "> Raw: [o](../raw/o.md); [p](../raw/p.md)"
    return make_wiki(
        {
            "wiki/a.md": f"# A\n\n{links}\n\n{body}\n",
            "raw/o.md": f"# O\n\n{raw}\n",
            "raw/p.md": "# P\n\nNothing.\n",
        }
    )


def test_plants_nothing_where_it_would_not_change_a_claim(
    make_wiki: MakeWiki, tmp_path: Path
) -> None:
    """Footnotes, link references, comments, code under a list item and quotations."""
    wiki = one_article(
        make_wiki,
        """Gates open[^1] and [close][2]

<!--
The gate is 3 metres tall.
-->

- Run this

    ```
    The gate is 3 metres tall.
    ```

They wrote "the gate is always open. It was never shut" on it""",
        raw="1 2 3",
    )

    with pytest.raises(CheckError, match="nowhere to plant"):
        run(wiki, tmp_path / "out")


def test_an_abbreviation_does_not_end_a_sentence(make_wiki: MakeWiki, tmp_path: Path) -> None:
    run(one_article(make_wiki, "Pass a name, e.g. `alpha` or John."), tmp_path / "out")

    [fault] = answer_key(tmp_path / "out")
    assert fault["type"] == "invented_claim"
    judged = read(tmp_path / "out" / "hybrid" / "corrupted" / "findings.json")["articles"][0]
    assert fault["sentence"] == judged["claims"][-1]["claim"]["text"]


def test_another_type_of_finding_on_changed_text_is_neither_a_catch_nor_a_false_alarm(
    make_wiki: MakeWiki, tmp_path: Path
) -> None:
    """Raw Source one backs the negated sentence, which Raw Source two contradicts."""
    wiki = make_wiki(
        {
            "wiki/a.md": "# A\n\n> Raw: [o](../raw/press/one.md); [p](../raw/two.md)\n\n"
            "- The handle is made of oak.\n",
            "raw/press/one.md": ONE,
            "raw/two.md": TWO,
        }
    )

    [scored] = run(wiki, tmp_path / "out", SentenceLLM(disputed=("not made of oak",)))["runs"]

    assert scored["scores"]["negated_claim"]["caught"] == 0
    assert scored["scores"]["blended_contradiction"]["false_alarms"] == 0


@pytest.mark.parametrize("raw_dir", ["../elsewhere", "/elsewhere"])
def test_refuses_folders_that_may_lie_outside_the_wiki(
    make_wiki: MakeWiki, tmp_path: Path, raw_dir: str
) -> None:
    with pytest.raises(CheckError, match="inside the Wiki"):
        bench(
            make_wiki(FILES),
            providers=providers_with(FakeLLM()),
            output_dir=tmp_path / "out",
            layout=Layout(raw_dir=Path(raw_dir)),
        )


def test_refuses_a_wiki_with_nowhere_to_plant(make_wiki: MakeWiki, tmp_path: Path) -> None:
    wiki = make_wiki({"wiki/gamma.md": UNLINKED, "raw/press/one.md": ONE})

    with pytest.raises(CheckError, match="nowhere to plant"):
        run(wiki, tmp_path / "out")


def test_refuses_to_write_inside_the_wiki(make_wiki: MakeWiki) -> None:
    wiki = make_wiki(FILES)

    with pytest.raises(CheckError, match="inside the Wiki"):
        run(wiki, wiki / "out")


def test_refuses_a_cache_directory_inside_the_wiki(
    make_wiki: MakeWiki, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The embedding model is kept there."""
    wiki = make_wiki(FILES)
    monkeypatch.setenv("LLM_WIKI_EVAL_CACHE_DIR", str(wiki / "raw" / ".cache"))

    with pytest.raises(CheckError, match="inside the Wiki"):
        run(wiki, tmp_path / "out")


def test_compares_retrieval_with_full_context_on_the_same_faults(
    make_wiki: MakeWiki, tmp_path: Path
) -> None:
    results = run(
        make_wiki(FILES),
        tmp_path / "out",
        retrieval=(RetrievalMode.HYBRID, RetrievalMode.FULL_CONTEXT),
    )

    assert [scored["retrieval"] for scored in results["runs"]] == ["hybrid", "full_context"]
    for scored in results["runs"]:
        assert scored["usage"]["llm_calls"] > 0
        for copy in ("corrupted", "clean"):
            findings = read(tmp_path / "out" / scored["retrieval"] / copy / "findings.json")
            assert findings["retrieval"] == scored["retrieval"]


def test_keeps_only_embeddings_in_the_user_cache_and_reuses_them(
    make_wiki: MakeWiki, tmp_path: Path, cache_dir: Path
) -> None:
    long = "\n\n".join(f"Widget {n} is blue. {'x' * 900}{n}" for n in range(5))
    wiki = make_wiki({**FILES, "raw/press/one.md": FILES["raw/press/one.md"] + "\n" + long})
    first, second = FakeEmbedder(), FakeEmbedder()

    for embedder in (first, second):
        bench(
            wiki,
            providers=providers_with(SentenceLLM(), embedder),
            output_dir=tmp_path / "out",
            faults_per_type=2,
        )

    assert first.embedded
    assert second.embedded == []
    assert [path.name for path in cache_dir.rglob("*.sqlite3*")] == ["embeddings.sqlite3"]


def command(
    wiki: Path,
    out: Path,
    *options: str,
    ask: Callable[[str], bool] | None = None,
    baseline: Baseline | None = None,
    llm: SentenceLLM | None = None,
) -> tuple[int, list[str], SentenceLLM]:
    models: list[str] = []
    llm = llm or SentenceLLM()

    def make_providers(model: str) -> Providers:
        models.append(model)
        llm.name = model
        return providers_with(llm)

    def never_asked(question: str) -> bool:
        raise AssertionError(f"asked {question!r}")

    argv = ["bench", str(wiki), "-o", str(out), "--faults-per-type", "2", *options]
    status = main(
        argv,
        make_providers=make_providers,
        make_baseline=lambda _: baseline,
        ask=ask or never_asked,
    )
    return status, models, llm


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
    for fault_type in ("swapped literal", "invented claim", "negated claim"):
        assert len(re.findall(rf"^\s*{fault_type} +2 +0 +0% +n/a$", printed, re.M)) == 2
    assert str(out / "bench.json") in printed


def test_command_counts_the_misses_by_where_they_were_lost(
    make_wiki: MakeWiki, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    """Over both seeds: one invention is skipped, and the judge accepts the other three, all four
    swaps and all four negations."""
    wiki = make_wiki(FILES)
    run(wiki, tmp_path / "dry", seeds=(7, 8))
    skipped = planted(tmp_path / "dry", "invented_claim")[0]["sentence"]

    llm = SentenceLLM(extracted={skipped: []})
    command(wiki, tmp_path / "out", "--yes", "--seed", "7,8", llm=llm)

    printed = capsys.readouterr().out
    assert re.search(r"^ *invented claim +4 +0 +0%", printed, re.M)
    assert re.findall(r"^  Missed faults: .*|^    \d+ .*", printed, re.M) == [
        "  Missed faults: 12",
        "    1 no Claim taken from the sentence",
        "    0 planted detail left out of the Claim",
        "    11 Claim accepted by the judge",
        "    0 not judged, because of a broken LLM answer",
        "    0 unclear",
    ]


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

    for modes in ((RetrievalMode.HYBRID,), (RetrievalMode.HYBRID, RetrievalMode.FULL_CONTEXT)):
        bench(
            wiki,
            providers=providers_with(FakeLLM()),
            output_dir=tmp_path / "out",
            retrieval=modes,
            confirm=decline,
        )

    assert estimates[1].articles == 2 * estimates[0].articles


def test_the_estimate_covers_every_seed(
    make_wiki: MakeWiki, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    command(make_wiki(FILES), tmp_path / "out", "--dry-run", "--seed", "7,8,9")

    # Two linked Articles in each of three corrupted copies and the unmodified one.
    assert "Articles:  8" in capsys.readouterr().out


@pytest.mark.parametrize("value", ["", "1,", "one", "1,1"])
def test_command_refuses_a_bad_list_of_seeds(
    make_wiki: MakeWiki, tmp_path: Path, value: str
) -> None:
    with pytest.raises(SystemExit) as stopped:
        command(make_wiki(FILES), tmp_path / "out", "--seed", value)
    assert stopped.value.code == 2


def test_the_estimate_expects_claims_that_compare_whole_raw_sources(
    make_wiki: MakeWiki, tmp_path: Path
) -> None:
    long_one, long_two = (text + "\n\nThe lid is round." * 1000 for text in (ONE, TWO))
    wiki = make_wiki({**FILES, "raw/press/one.md": long_one, "raw/press/two.md": long_two})
    estimates: list[Estimate] = []

    def decline(estimate: Estimate) -> bool:
        estimates.append(estimate)
        return False

    bench(
        wiki,
        providers=providers_with(FakeLLM()),
        output_dir=tmp_path / "out",
        retrieval=(RetrievalMode.HYBRID,),
        confirm=decline,
    )

    [estimate] = estimates
    both_whole = (len(long_one) + len(long_two)) // 4
    assert any(call.input_tokens > both_whole for call in estimate.calls)


def test_a_misattributed_claim_on_the_unmodified_copy_is_a_false_alarm(
    make_wiki: MakeWiki, tmp_path: Path
) -> None:
    wiki = make_wiki(
        {
            "wiki/a.md": "# A\n\n> Raw: [two](../raw/two.md)\n\nThe gate is red.\n",
            "raw/one.md": "# One\n\nThe gate is red.\n",
            "raw/two.md": TWO,
        }
    )

    results = run(wiki, tmp_path / "out")

    [scored] = results["runs"]
    assert scored["clean"]["false_alarms"] == {"misattributed_claim": 1}
    assert scored["clean"]["flagged_claims"] == 1


def test_scores_a_baseline_on_the_same_faults(make_wiki: MakeWiki, tmp_path: Path) -> None:
    """Scored low: one of two swaps and one sound sentence."""
    wiki = make_wiki(FILES)
    run(wiki, tmp_path / "dry")
    swaps = planted(tmp_path / "dry", "swapped_literal")
    low = (swaps[0]["planted"], "Apprentices must wear gloves.")

    results = run(wiki, tmp_path / "out", baseline=FakeBaseline(low=low))

    assert answer_key(tmp_path / "out") == answer_key(tmp_path / "dry")
    [scored] = results["runs"]
    baseline = scored["baseline"]
    assert baseline["name"] == "Fake"
    assert baseline["scores"]["swapped_literal"] == {
        "planted": 2,
        "caught": 1,
        "recall": 0.5,
        "matching_findings": 1,
        "false_alarms": 1,
        "precision": 0.5,
        "caught_by": {"low_faithfulness": 1},
        "missed": [swaps[1]["id"]],
    }
    assert baseline["scores"]["negated_claim"]["recall"] == 0.0
    # Eight sentences no Disputed block covers.
    assert baseline["clean"] == {
        "sentences": 8,
        "flagged_sentences": 1,
        "false_alarm_rate": 0.125,
    }


def test_a_baseline_is_scored_on_every_seed(make_wiki: MakeWiki, tmp_path: Path) -> None:
    wiki = make_wiki(FILES)
    run(wiki, tmp_path / "dry", seeds=(7, 8))
    target = planted(tmp_path / "dry", "invented_claim")[-1]

    baseline = FakeBaseline(low=(target["planted"],))
    [scored] = run(wiki, tmp_path / "out", seeds=(7, 8), baseline=baseline)["runs"]

    score = scored["baseline"]["scores"]["invented_claim"]
    assert (target["seed"], score["planted"], score["caught"]) == (8, 4, 1)
    assert len(baseline.contexts) == 10 + 10 + 8  # sentences of both corrupted copies, then clean


def test_a_baseline_gets_the_passages_of_the_retrieval_mode(
    make_wiki: MakeWiki, tmp_path: Path
) -> None:
    baseline = FakeBaseline()
    long = "\n\n".join(f"Widget {n} is blue. {'x' * 900}{n}" for n in range(6))
    wiki = make_wiki({**FILES, "raw/press/one.md": ONE + "\n" + long})

    run(wiki, tmp_path / "hybrid", baseline=baseline)
    hybrid = list(baseline.contexts)
    baseline.contexts.clear()
    run(wiki, tmp_path / "full", retrieval=(RetrievalMode.FULL_CONTEXT,), baseline=baseline)

    assert all(len(contexts) == 2 for contexts in [*hybrid, *baseline.contexts])
    assert min(len(one) for one, _ in hybrid) < len(baseline.contexts[0][0])
    assert {one for one, _ in baseline.contexts} == {ONE + "\n" + long}


def test_a_sentence_the_baseline_cannot_score_is_not_flagged(
    make_wiki: MakeWiki, tmp_path: Path
) -> None:
    results = run(make_wiki(FILES), tmp_path / "out", baseline=FakeBaseline(score=None))

    baseline = results["runs"][0]["baseline"]
    assert (baseline["clean"]["sentences"], baseline["sentences_not_scored"]) == (0, 18)


def test_the_usage_of_a_baseline_is_kept_apart(make_wiki: MakeWiki, tmp_path: Path) -> None:
    wiki = make_wiki(FILES)
    llm = SentenceLLM()
    alone = run(wiki, tmp_path / "alone")["runs"][0]

    both = run(wiki, tmp_path / "both", llm, baseline=FakeBaseline(llm=llm))["runs"][0]

    assert alone["baseline"] is None
    assert both["usage"]["llm_calls"] == alone["usage"]["llm_calls"]
    # One call a sentence: 8 in the unmodified copy, and 2 invented ones more in the other.
    assert both["baseline"]["usage"]["llm_calls"] == 8 + 10
    assert "claims" not in both["baseline"]["usage"]


def test_the_scores_of_the_evaluator_survive_a_baseline_that_fails(
    make_wiki: MakeWiki, tmp_path: Path
) -> None:
    out = tmp_path / "out"

    with pytest.raises(InterruptedRunError):
        run(make_wiki(FILES), out, baseline=FakeBaseline(error=InterruptedRunError()))

    assert answer_key(out)
    [scored] = read(out / "bench.json")["runs"]
    swapped = scored["scores"]["swapped_literal"]
    assert (swapped["planted"], swapped["recall"]) == (2, 0.0)
    assert scored["baseline"] is None


def test_command_adds_a_baseline_column_and_counts_it_in_the_estimate(
    make_wiki: MakeWiki, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    wiki = make_wiki(FILES)

    def calls_estimated(baseline: Baseline | None) -> int:
        command(wiki, tmp_path / "out", "--dry-run", baseline=baseline)
        printed = capsys.readouterr().out
        assert ("include the Fake baseline" in printed) == (baseline is not None)
        return int(re.findall(r"LLM calls: about (\d+)", printed)[0])

    assert calls_estimated(FakeBaseline()) == calls_estimated(None) + 8 + 10

    command(wiki, tmp_path / "out", "--yes", baseline=FakeBaseline())

    printed = capsys.readouterr().out
    assert re.search(r"^ *Planted Fault .* Fake recall +Fake precision$", printed, re.M)
    assert re.search(r"^ *blended contradiction +n/a +n/a +n/a +n/a +n/a +n/a$", printed, re.M)
    assert "Unmodified copy, Fake: 0 of 8 sentences flagged (0%)" in printed


def test_command_skips_ragas_when_it_is_not_installed(
    make_wiki: MakeWiki,
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setitem(sys.modules, "ragas", None)
    out = tmp_path / "out"

    status = main(
        ["bench", str(make_wiki(FILES)), "-o", str(out), "--yes"],
        make_providers=lambda _: providers_with(SentenceLLM()),
    )

    printed = capsys.readouterr()
    assert status == 0
    assert read(out / "bench.json")["runs"][0]["baseline"] is None
    assert "Ragas" not in printed.out
    assert "Ragas is not installed" in printed.err


def git(repository: Path, *args: str) -> str:
    """Runs git in `repository` without the user's settings, which could ask to sign commits."""
    env = {
        "PATH": os.environ["PATH"],
        "GIT_CONFIG_GLOBAL": os.devnull,
        "GIT_CONFIG_NOSYSTEM": "1",
        "GIT_AUTHOR_NAME": "Test",
        "GIT_AUTHOR_EMAIL": "test@example.com",
        "GIT_COMMITTER_NAME": "Test",
        "GIT_COMMITTER_EMAIL": "test@example.com",
    }
    done = subprocess.run(
        ["git", *args], cwd=repository, env=env, capture_output=True, text=True, check=True
    )
    return done.stdout.strip()


def committed(folder: Path) -> str:
    """Makes `folder` a git repository with everything in it committed; gives the commit."""
    git(folder, "init", "--quiet")
    git(folder, "add", ".")
    git(folder, "commit", "--quiet", "-m", "Wiki")
    return git(folder, "rev-parse", "HEAD")


@pytest.fixture
def outside_git(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Keeps git from finding a repository above the test's folder."""
    monkeypatch.setenv("GIT_CEILING_DIRECTORIES", str(tmp_path.parent))


@pytest.mark.usefixtures("outside_git")
def test_records_the_commit_of_a_committed_wiki(make_wiki: MakeWiki, tmp_path: Path) -> None:
    wiki = make_wiki(FILES)
    commit = committed(wiki)

    results = run(wiki, tmp_path / "out")

    assert results["wiki_commit"] == {"sha": commit, "uncommitted_changes": False}


@pytest.mark.usefixtures("outside_git")
def test_records_an_article_edited_since_the_commit(make_wiki: MakeWiki, tmp_path: Path) -> None:
    wiki = make_wiki(FILES)
    commit = committed(wiki)
    article = wiki / "wiki/press/beta.md"
    article.write_text(BETA + "\nThe press is loud.\n", encoding="utf-8")

    results = run(wiki, tmp_path / "out")

    assert results["wiki_commit"] == {"sha": commit, "uncommitted_changes": True}


@pytest.mark.usefixtures("outside_git")
def test_changes_outside_the_wiki_folder_do_not_count(make_wiki: MakeWiki, tmp_path: Path) -> None:
    wiki = make_wiki(FILES)
    commit = committed(tmp_path)
    (tmp_path / "notes.md").write_text("Not part of the Wiki.\n", encoding="utf-8")

    results = run(wiki, tmp_path / "out")

    assert results["wiki_commit"] == {"sha": commit, "uncommitted_changes": False}


@pytest.mark.usefixtures("outside_git")
def test_records_no_commit_for_a_wiki_in_a_folder_git_ignores(
    make_wiki: MakeWiki, tmp_path: Path
) -> None:
    wiki = make_wiki(FILES)
    (tmp_path / ".gitignore").write_text("my-wiki/\nout/\n", encoding="utf-8")
    committed(tmp_path)

    results = run(wiki, tmp_path / "out")

    assert results["wiki_commit"] is None


@pytest.mark.usefixtures("outside_git")
def test_files_git_ignores_under_the_wiki_folder_do_not_count(
    make_wiki: MakeWiki, tmp_path: Path
) -> None:
    wiki = make_wiki({**FILES, ".gitignore": ".DS_Store\n"})
    commit = committed(wiki)
    (wiki / "wiki/press/.DS_Store").write_text("Finder settings\n", encoding="utf-8")

    results = run(wiki, tmp_path / "out")

    assert results["wiki_commit"] == {"sha": commit, "uncommitted_changes": False}


@pytest.mark.usefixtures("outside_git")
def test_records_a_file_added_under_the_wiki_folder_since_the_commit(
    make_wiki: MakeWiki, tmp_path: Path
) -> None:
    wiki = make_wiki(FILES)
    commit = committed(wiki)
    (wiki / "wiki/press/delta.md").write_text("# Delta\n", encoding="utf-8")

    results = run(wiki, tmp_path / "out")

    assert results["wiki_commit"] == {"sha": commit, "uncommitted_changes": True}


@pytest.mark.usefixtures("outside_git")
def test_records_no_commit_for_a_wiki_outside_git(make_wiki: MakeWiki, tmp_path: Path) -> None:
    results = run(make_wiki(FILES), tmp_path / "out")

    assert results["wiki_commit"] is None


SCORE_TOTALS = ("planted", "caught", "recall", "false_alarms", "precision")


def test_writes_a_summary_whose_totals_match_bench_json(
    make_wiki: MakeWiki, tmp_path: Path
) -> None:
    out = tmp_path / "out"

    results = run(
        make_wiki(FILES),
        out,
        SentenceLLM(wrong=("The trays are emptied weekly",)),
        seeds=(7, 8),
        retrieval=(RetrievalMode.HYBRID, RetrievalMode.FULL_CONTEXT),
    )

    summary = read(out / "summary.json")
    assert summary["schema_version"] == 1
    assert summary["produced_by"] == results["produced_by"]
    assert summary["wiki"] == "my-wiki"
    assert summary["articles"] == 3
    assert summary["raw_sources"] == 2
    assert summary["options"] == {
        "model": results["model"],
        "extraction_model": results["extraction_model"],
        "seeds": [7, 8],
        "faults_per_type": 2,
        "retrieval": ["hybrid", "full_context"],
        "labels": False,
        "contradictions": False,
    }
    assert [each["retrieval"] for each in summary["runs"]] == ["hybrid", "full_context"]
    for totals, scored in zip(summary["runs"], results["runs"], strict=True):
        assert totals["scores"] == {
            fault_type: {name: score[name] for name in SCORE_TOTALS}
            for fault_type, score in scored["scores"].items()
        }
        assert totals["clean"] == {
            "claims": scored["clean"]["claims"],
            "flagged_claims": scored["clean"]["flagged_claims"],
            "false_alarms": scored["clean"]["false_alarms"],
        }
    assert summary["runs"][0]["clean"]["false_alarms"] == {"unsupported_claim": 1}


def sentences_of(article: str) -> list[str]:
    """Every sentence of an Article, headings and quoted lines included, without Markdown marks."""
    lines = (line.lstrip("#> -*").strip() for line in article.splitlines())
    text = " ".join(line for line in lines if line)
    return [sentence for sentence in re.split(r"(?<=[.:;])\s+", text) if sentence]


def test_the_summary_holds_no_text_or_path_of_the_wiki(make_wiki: MakeWiki, tmp_path: Path) -> None:
    wiki, out = make_wiki(FILES), tmp_path / "out"
    llm = SentenceLLM(wrong=("The trays are emptied weekly", "4,200"))

    results = run(wiki, out, llm, seeds=(7, 8), baseline=FakeBaseline())

    summary = (out / "summary.json").read_text(encoding="utf-8")
    articles = [text for path, text in FILES.items() if path.startswith("wiki/")]
    sentences = [sentence for article in articles for sentence in sentences_of(article)]
    assert len(sentences) > 20
    faults = answer_key(out)
    assert len(faults) == 12
    # What was planted can be a word as short as "is", so it is looked for in its sentence, before
    # and after. An invented sentence has nothing before.
    texts = [
        text
        for fault in faults
        for text in (
            fault["sentence"],
            fault["sentence"].replace(fault["planted"], fault["original"]),
        )
        if text
    ]
    assert any(outcome["caught_by"] for outcome in results["runs"][0]["faults"])
    for text in (*sentences, *texts):
        assert text not in summary
    for path in (*FILES, str(wiki), str(tmp_path)):
        assert path not in summary


@pytest.mark.usefixtures("outside_git")
def test_the_summary_gives_the_commit_of_the_wiki(make_wiki: MakeWiki, tmp_path: Path) -> None:
    wiki, out = make_wiki(FILES), tmp_path / "out"
    commit = committed(wiki)
    (wiki / "wiki/press/beta.md").write_text(BETA + "\nThe press is loud.\n", encoding="utf-8")

    run(wiki, out)

    summary = read(out / "summary.json")
    assert summary["wiki_commit"] == {"sha": commit, "uncommitted_changes": True}


def test_the_summary_gives_the_commit_of_the_evaluator_run_from_a_checkout(
    make_wiki: MakeWiki, tmp_path: Path
) -> None:
    source = Path(llm_wiki_eval.__file__).parent
    try:
        sha = git(source, "rev-parse", "HEAD")
    except (OSError, subprocess.CalledProcessError):
        pytest.skip("the tests don't run from a git checkout")
    if not git(source, "ls-files", "--", "."):
        pytest.skip("the tests don't run from a git checkout")
    out = tmp_path / "out"

    run(make_wiki(FILES), out)

    commit = read(out / "summary.json")["evaluator_commit"]
    assert commit["sha"] == sha
    # Anywhere in the checkout, as in uv.lock, but not in files git ignores.
    changes = git(source, "status", "--porcelain", "--untracked-files=all", "--", ":/")
    assert commit["uncommitted_changes"] == bool(changes)
