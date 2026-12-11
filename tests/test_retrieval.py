"""Keyword retrieval: each Claim is judged against the passages of a Raw Source that match it."""

import json
from pathlib import Path
from typing import Any

import pytest
from conftest import RAW, MakeWiki, tree_hash
from fakes import CONTRADICTED, NOT_FOUND, SUPPORTED, FakeLLM

from llm_wiki_eval.cli import evaluate, main
from llm_wiki_eval.core import Providers

ARTICLE = """# Widgets

> Raw: [widgets](../raw/widgets.md)

Widgets are painted blue at the factory.
"""

FILLER = "\n\n".join(
    f"Section {n} covers gadget number {n}, its gears, springs and levers in detail. " * 4
    for n in range(1, 13)
)

LONG_RAW = f"""# Widget handbook

> Source: https://example.com/handbook
> Branch: V2

{FILLER}

The factory paints every widget blue before shipping.

{FILLER}
"""


def verdicts(output_dir: Path) -> list[dict[str, Any]]:
    document = json.loads((output_dir / "findings.json").read_text(encoding="utf-8"))
    return [v for article in document["articles"] for c in article["claims"] for v in c["verdicts"]]


def test_judges_a_claim_against_the_passages_that_match_it(
    make_wiki: MakeWiki, tmp_path: Path
) -> None:
    wiki = make_wiki({"wiki/widgets.md": ARTICLE, "raw/widgets.md": LONG_RAW})
    llm = FakeLLM(claims={"# Widgets": [("Widgets are painted blue.", "Widgets are painted blue")]})
    out = tmp_path / "out"

    evaluate(wiki, providers=Providers(llm=llm), output_dir=out)

    [verdict] = verdicts(out)
    passage = verdict["passage"]
    assert "The factory paints every widget blue before shipping." in passage
    assert "> Branch: V2" in passage, "the title and metadata header always go along"
    assert "gadget number 7" not in passage
    assert len(passage) < len(LONG_RAW) / 3
    document = json.loads((out / "findings.json").read_text(encoding="utf-8"))
    assert document["retrieval"] == "keyword"
    assert "Retrieval: keyword" in (out / "report.md").read_text(encoding="utf-8")


def test_full_context_mode_judges_against_the_whole_raw_source(
    make_wiki: MakeWiki, tmp_path: Path, cache_dir: Path
) -> None:
    wiki = make_wiki({"wiki/widgets.md": ARTICLE, "raw/widgets.md": LONG_RAW})
    llm = FakeLLM(claims={"# Widgets": [("Widgets are painted blue.", "Widgets are painted blue")]})
    out = tmp_path / "out"

    main(
        ["eval", str(wiki), "-o", str(out), "--full-context", "--yes"],
        make_providers=lambda _: Providers(llm),
    )

    assert [v["passage"] for v in verdicts(out)] == [None]
    document = json.loads((out / "findings.json").read_text(encoding="utf-8"))
    assert document["raw_sources"] == {"raw/widgets.md": LONG_RAW}
    assert document["retrieval"] == "full_context"
    assert not any(cache_dir.rglob("*.sqlite3*"))


def test_keeps_its_index_in_the_cache_directory_from_the_environment(
    make_wiki: MakeWiki, tmp_path: Path, cache_dir: Path
) -> None:
    wiki = make_wiki({"wiki/widgets.md": ARTICLE, "raw/widgets.md": LONG_RAW})
    before = tree_hash(wiki)

    main(
        ["eval", str(wiki), "-o", str(tmp_path / "out"), "--yes"],
        make_providers=lambda _: Providers(FakeLLM()),
    )

    assert any(cache_dir.rglob("*.sqlite3"))
    assert tree_hash(wiki) == before


def test_refuses_a_cache_directory_inside_the_wiki(
    make_wiki: MakeWiki,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    wiki = make_wiki({"wiki/widgets.md": ARTICLE, "raw/widgets.md": LONG_RAW})
    monkeypatch.setenv("LLM_WIKI_EVAL_CACHE_DIR", str(wiki / "raw" / ".cache"))
    before = tree_hash(wiki)

    status = main(
        ["eval", str(wiki), "-o", str(tmp_path / "out"), "--yes"],
        make_providers=lambda _: Providers(FakeLLM()),
    )

    assert status == 2
    assert "inside the Wiki" in capsys.readouterr().err
    assert tree_hash(wiki) == before


def test_a_raw_source_that_changed_since_the_last_run_is_searched_as_it_is_now(
    make_wiki: MakeWiki, tmp_path: Path
) -> None:
    wiki = make_wiki({"wiki/widgets.md": ARTICLE, "raw/widgets.md": LONG_RAW})
    llm = FakeLLM(claims={"# Widgets": [("Widgets are painted blue.", "Widgets are painted blue")]})
    evaluate(wiki, providers=Providers(llm=llm), output_dir=tmp_path / "first")
    changed = LONG_RAW.replace("paints every widget blue", "paints every widget green")
    (wiki / "raw/widgets.md").write_text(changed, encoding="utf-8")

    evaluate(wiki, providers=Providers(llm=llm), output_dir=tmp_path / "second")

    [verdict] = verdicts(tmp_path / "second")
    assert "The factory paints every widget green before shipping." in verdict["passage"]


def test_a_claim_matching_no_passage_is_judged_against_the_whole_raw_source(
    make_wiki: MakeWiki, tmp_path: Path
) -> None:
    wiki = make_wiki({"wiki/widgets.md": ARTICLE, "raw/widgets.md": LONG_RAW})
    llm = FakeLLM(
        claims={"# Widgets": [("The sprockets of V2 rust.", "Widgets are painted")]},
        verdicts={("The sprockets of V2 rust.", "Branch: V2"): (NOT_FOUND, "No sprockets.")},
    )
    out = tmp_path / "out"

    evaluate(wiki, providers=Providers(llm=llm), output_dir=out)

    [verdict] = verdicts(out)
    assert (verdict["verdict"], verdict["reason"], verdict["passage"]) == (
        "not_found",
        "No sprockets.",
        None,
    )


REWORDED = "Widgets get an azure coat, whatever their gears, springs and levers."
"""Shares words with the filler of `REWORDED_RAW`, and none with the sentence that backs it up."""
REWORDED_RAW = LONG_RAW.replace("every widget blue", "every item blue")


def rewording_llm(answer: str) -> FakeLLM:
    """The sentence on painting gets `answer`; passages without it, Not Found."""
    return FakeLLM(
        claims={"# Widgets": [(REWORDED, "Widgets are painted blue")]},
        verdicts={
            (REWORDED, "The factory paints every item blue"): (answer, "On painting."),
            (REWORDED, "gadget number"): (NOT_FOUND, "Nothing on coats."),
        },
        queries={REWORDED: "factory paints blue shipping"},
    )


@pytest.mark.parametrize(
    ("answer", "found"),
    [(SUPPORTED, []), (CONTRADICTED, [("unsupported_claim", "contradicted")])],
)
def test_a_claim_not_found_is_judged_again_against_passages_for_a_reformulated_query(
    make_wiki: MakeWiki, tmp_path: Path, answer: str, found: list[tuple[str, str]]
) -> None:
    wiki = make_wiki({"wiki/widgets.md": ARTICLE, "raw/widgets.md": REWORDED_RAW})
    llm = rewording_llm(answer)
    out = tmp_path / "out"

    evaluate(wiki, providers=Providers(llm=llm), output_dir=out)

    [verdict] = verdicts(out)
    assert "The factory paints every item blue before shipping." in verdict["passage"]
    findings = json.loads((out / "findings.json").read_text(encoding="utf-8"))["findings"]
    assert [(f["type"], f["verdict"]) for f in findings] == found


TRANSCRIPT = " ".join(
    [f"Then we talked about gadget {n} and how its springs work." for n in range(200)]
    + ["The factory paints every widget blue before shipping."]
    + [f"Later we covered lever {n} and its hinges." for n in range(200)]
)


def test_a_transcript_on_one_long_line_is_searched_in_parts(
    make_wiki: MakeWiki, tmp_path: Path
) -> None:
    wiki = make_wiki({"wiki/widgets.md": ARTICLE, "raw/widgets.md": f"# Talk\n\n{TRANSCRIPT}\n"})
    llm = FakeLLM(claims={"# Widgets": [("Widgets are painted blue.", "Widgets are painted blue")]})
    out = tmp_path / "out"

    evaluate(wiki, providers=Providers(llm=llm), output_dir=out)

    [verdict] = verdicts(out)
    assert "paints every widget blue" in verdict["passage"]
    assert "gadget 3 " not in verdict["passage"]
    assert "lever 196 " not in verdict["passage"]


def test_cache_clear_removes_the_cache(
    make_wiki: MakeWiki,
    tmp_path: Path,
    cache_dir: Path,
    capsys: pytest.CaptureFixture[str],
) -> None:
    wiki = make_wiki({"wiki/widgets.md": ARTICLE, "raw/widgets.md": LONG_RAW})
    main(
        ["eval", str(wiki), "-o", str(tmp_path / "out"), "--yes"],
        make_providers=lambda _: Providers(FakeLLM()),
    )

    status = main(["cache", "clear"])

    assert status == 0
    assert not cache_dir.exists()
    assert f"Cleared the cache at {cache_dir}" in capsys.readouterr().out
    assert main(["cache", "clear"]) == 0
    assert f"No cache at {cache_dir}" in capsys.readouterr().out


def test_cache_clear_leaves_a_directory_it_did_not_make(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    home = tmp_path / "home"
    (home / "retrieval").mkdir(parents=True)
    (home / "retrieval" / "notes.sqlite3").write_text("mine", encoding="utf-8")
    monkeypatch.setenv("LLM_WIKI_EVAL_CACHE_DIR", str(home))
    before = tree_hash(home)

    status = main(["cache", "clear"])

    assert status == 2
    assert "nothing was removed" in capsys.readouterr().err
    assert tree_hash(home) == before


def test_cache_clear_keeps_files_it_did_not_make_inside_the_cache(
    make_wiki: MakeWiki, tmp_path: Path, cache_dir: Path
) -> None:
    wiki = make_wiki({"wiki/widgets.md": ARTICLE, "raw/widgets.md": LONG_RAW})
    main(
        ["eval", str(wiki), "-o", str(tmp_path / "out"), "--yes"],
        make_providers=lambda _: Providers(FakeLLM()),
    )
    (cache_dir / "retrieval" / "keep.txt").write_text("mine", encoding="utf-8")
    (cache_dir / "other.txt").write_text("mine", encoding="utf-8")

    main(["cache", "clear"])

    assert sorted(p.relative_to(cache_dir).as_posix() for p in cache_dir.rglob("*")) == [
        "CACHEDIR.TAG",
        "other.txt",
        "retrieval",
        "retrieval/keep.txt",
    ]


def test_eval_reports_indexing_on_stderr(
    make_wiki: MakeWiki, tmp_path: Path, cache_dir: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    wiki = make_wiki({"wiki/widgets.md": ARTICLE, "raw/widgets.md": LONG_RAW, "raw/other.md": RAW})
    run = ["eval", str(wiki), "-o", str(tmp_path / "out"), "--yes"]

    main(run, make_providers=lambda _: Providers(FakeLLM()))
    first = capsys.readouterr().err.splitlines()
    (wiki / "raw/other.md").write_text(RAW + "\nWidgets are light.\n", encoding="utf-8")
    main(run, make_providers=lambda _: Providers(FakeLLM()))
    second = capsys.readouterr().err.splitlines()
    main([*run, "--full-context"], make_providers=lambda _: Providers(FakeLLM()))
    full_context = capsys.readouterr().err

    assert first[:2] == [
        f"Indexing 2 Raw Sources in {cache_dir}...",
        "Indexed 2 Raw Sources (2 new or changed)",
    ]
    assert second[1] == "Indexed 2 Raw Sources (1 new or changed)"
    assert "Index" not in full_context
