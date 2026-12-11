"""Hybrid retrieval: each Claim is judged against the passages of a Raw Source that match it."""

import json
import shutil
from pathlib import Path
from typing import Any

import pytest
from conftest import RAW, MakeWiki, tree_hash
from fakes import CONTRADICTED, NOT_FOUND, SUPPORTED, FakeEmbedder, FakeLLM, providers_with

from llm_wiki_eval.cli import evaluate, main
from llm_wiki_eval.cli.providers import LocalEmbedder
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

    evaluate(wiki, providers=providers_with(llm), output_dir=out)

    [verdict] = verdicts(out)
    passage = verdict["passage"]
    assert "The factory paints every widget blue before shipping." in passage
    assert "> Branch: V2" in passage, "the title and metadata header always go along"
    assert "gadget number 7" not in passage
    assert len(passage) < len(LONG_RAW) / 2
    document = json.loads((out / "findings.json").read_text(encoding="utf-8"))
    assert document["retrieval"] == "hybrid"
    assert "Retrieval: hybrid" in (out / "report.md").read_text(encoding="utf-8")


def test_finds_a_passage_that_says_the_claim_in_other_words(
    make_wiki: MakeWiki, tmp_path: Path
) -> None:
    wiki = make_wiki({"wiki/widgets.md": ARTICLE, "raw/widgets.md": LONG_RAW})
    # Shares only "gadget" with the Raw Source, in passages about something else.
    claim = "Gadget casings get an azure coat."
    llm = FakeLLM(claims={"# Widgets": [(claim, "Widgets are painted blue")]})
    embedder = FakeEmbedder(
        meanings={"casings": "widget", "azure": "blue", "coat": "paints", "get": "factory"}
    )
    out = tmp_path / "out"

    evaluate(wiki, providers=providers_with(llm, embedder), output_dir=out)

    [verdict] = verdicts(out)
    assert "The factory paints every widget blue before shipping." in verdict["passage"]
    assert "gadget number" in verdict["passage"], "keyword matches are still given"


def test_keeps_the_best_match_of_each_search_when_they_agree_on_the_others(
    make_wiki: MakeWiki, tmp_path: Path
) -> None:
    """Keyword search reads "rusting" as "rust" and the embedder does not; the other way round for
    "gizmos corrode". Both find the two lesser passages."""
    said = ["Widget rusting rusted.", "Gizmos corrode.", "Widgets here.", "Widgets there.", "No."]
    # Each padded to a chunk of its own.
    raw = "# Talk\n\n" + "\n\n".join(f"{text} {'x' * 900}{n}" for n, text in enumerate(said))
    wiki = make_wiki({"wiki/widgets.md": ARTICLE, "raw/widgets.md": raw})
    llm = FakeLLM(claims={"# Widgets": [("Widgets rust.", "Widgets are painted")]})
    embedder = FakeEmbedder(meanings={"gizmos": "widgets", "corrode": "rust"})
    out = tmp_path / "out"

    evaluate(wiki, providers=providers_with(llm, embedder), output_dir=out)

    [verdict] = verdicts(out)
    assert "Widget rusting rusted." in verdict["passage"]
    assert "Gizmos corrode." in verdict["passage"]


def test_a_second_run_over_unchanged_raw_sources_embeds_nothing(
    make_wiki: MakeWiki, tmp_path: Path
) -> None:
    wiki = make_wiki({"wiki/widgets.md": ARTICLE, "raw/widgets.md": LONG_RAW})
    llm = FakeLLM(claims={"# Widgets": [("Widgets are painted blue.", "Widgets are painted blue")]})
    first, second = FakeEmbedder(), FakeEmbedder()

    evaluate(wiki, providers=providers_with(llm, first), output_dir=tmp_path / "first")
    evaluate(wiki, providers=providers_with(llm, second), output_dir=tmp_path / "second")

    assert first.embedded
    assert second.embedded == []
    assert verdicts(tmp_path / "second") == verdicts(tmp_path / "first")


def test_only_the_changed_part_of_a_raw_source_is_embedded_again(
    make_wiki: MakeWiki, tmp_path: Path
) -> None:
    wiki = make_wiki({"wiki/widgets.md": ARTICLE, "raw/widgets.md": LONG_RAW})
    evaluate(wiki, providers=providers_with(FakeLLM()), output_dir=tmp_path / "first")
    changed = LONG_RAW.replace("paints every widget blue", "paints every widget green")
    (wiki / "raw/widgets.md").write_text(changed, encoding="utf-8")
    embedder = FakeEmbedder()

    evaluate(wiki, providers=providers_with(FakeLLM(), embedder), output_dir=tmp_path / "second")

    [text] = embedder.embedded
    assert "paints every widget green" in text


def test_wikis_share_embeddings_of_the_same_text(make_wiki: MakeWiki, tmp_path: Path) -> None:
    wiki = make_wiki({"wiki/widgets.md": ARTICLE, "raw/widgets.md": LONG_RAW})
    other = tmp_path / "other-wiki"
    shutil.copytree(wiki, other)
    (other / "raw/widgets.md").rename(other / "raw/handbook.md")
    evaluate(wiki, providers=providers_with(FakeLLM()), output_dir=tmp_path / "first")
    embedder = FakeEmbedder()

    evaluate(other, providers=providers_with(FakeLLM(), embedder), output_dir=tmp_path / "second")

    assert embedder.embedded == []


def test_another_embedding_model_embeds_again(make_wiki: MakeWiki, tmp_path: Path) -> None:
    wiki = make_wiki({"wiki/widgets.md": ARTICLE, "raw/widgets.md": LONG_RAW})
    first, other = FakeEmbedder(), FakeEmbedder(name="other-embedder")

    evaluate(wiki, providers=providers_with(FakeLLM(), first), output_dir=tmp_path / "first")
    evaluate(wiki, providers=providers_with(FakeLLM(), other), output_dir=tmp_path / "second")

    assert other.embedded == first.embedded != []


def test_embeds_only_raw_sources_the_judged_articles_link_to(
    make_wiki: MakeWiki, tmp_path: Path
) -> None:
    other = LONG_RAW.replace("gadget", "sprocket")
    wiki = make_wiki(
        {"wiki/widgets.md": ARTICLE, "raw/widgets.md": LONG_RAW, "raw/other.md": other}
    )
    embedder = FakeEmbedder()

    evaluate(wiki, providers=providers_with(FakeLLM(), embedder), output_dir=tmp_path / "out")

    assert any("gadget" in text for text in embedder.embedded)
    assert not any("sprocket" in text for text in embedder.embedded)


@pytest.mark.parametrize("option", ["--full-context", "--dry-run"])
def test_embeds_nothing_when_no_passage_is_searched_for(
    make_wiki: MakeWiki, tmp_path: Path, option: str
) -> None:
    wiki = make_wiki({"wiki/widgets.md": ARTICLE, "raw/widgets.md": LONG_RAW})
    embedder = FakeEmbedder()

    status = main(
        ["eval", str(wiki), "-o", str(tmp_path / "out"), "--yes", option],
        make_providers=lambda _: providers_with(FakeLLM(), embedder),
    )

    assert status == 0
    assert embedder.embedded == []


def test_explains_an_embedding_model_that_cannot_be_downloaded(
    make_wiki: MakeWiki,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    """The real embedder, offline and with no model in the cache."""
    monkeypatch.setenv("HF_HUB_OFFLINE", "1")
    wiki = make_wiki({"wiki/widgets.md": ARTICLE, "raw/widgets.md": LONG_RAW})
    llm = FakeLLM()

    status = main(
        ["eval", str(wiki), "-o", str(tmp_path / "out"), "--yes"],
        make_providers=lambda _: Providers(llm=llm, embedder=LocalEmbedder()),
    )

    assert status == 2
    assert "--full-context" in capsys.readouterr().err
    assert llm.calls == 0


def test_full_context_mode_judges_against_the_whole_raw_source(
    make_wiki: MakeWiki, tmp_path: Path, cache_dir: Path
) -> None:
    wiki = make_wiki({"wiki/widgets.md": ARTICLE, "raw/widgets.md": LONG_RAW})
    llm = FakeLLM(claims={"# Widgets": [("Widgets are painted blue.", "Widgets are painted blue")]})
    out = tmp_path / "out"

    main(
        ["eval", str(wiki), "-o", str(out), "--full-context", "--yes"],
        make_providers=lambda _: providers_with(llm),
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
        make_providers=lambda _: providers_with(FakeLLM()),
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
        make_providers=lambda _: providers_with(FakeLLM()),
    )

    assert status == 2
    assert "inside the Wiki" in capsys.readouterr().err
    assert tree_hash(wiki) == before


def test_a_raw_source_that_changed_since_the_last_run_is_searched_as_it_is_now(
    make_wiki: MakeWiki, tmp_path: Path
) -> None:
    wiki = make_wiki({"wiki/widgets.md": ARTICLE, "raw/widgets.md": LONG_RAW})
    llm = FakeLLM(claims={"# Widgets": [("Widgets are painted blue.", "Widgets are painted blue")]})
    evaluate(wiki, providers=providers_with(llm), output_dir=tmp_path / "first")
    changed = LONG_RAW.replace("paints every widget blue", "paints every widget green")
    (wiki / "raw/widgets.md").write_text(changed, encoding="utf-8")

    evaluate(wiki, providers=providers_with(llm), output_dir=tmp_path / "second")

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

    evaluate(wiki, providers=providers_with(llm), output_dir=out)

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

    evaluate(wiki, providers=providers_with(llm), output_dir=out)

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

    evaluate(wiki, providers=providers_with(llm), output_dir=out)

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
        make_providers=lambda _: providers_with(FakeLLM()),
    )

    status = main(["cache", "clear"])

    assert status == 0
    assert not cache_dir.exists()
    assert f"Cleared the cache at {cache_dir}" in capsys.readouterr().out
    assert main(["cache", "clear"]) == 0
    assert f"No cache at {cache_dir}" in capsys.readouterr().out


def test_cache_clear_removes_the_embedding_model(
    make_wiki: MakeWiki, tmp_path: Path, cache_dir: Path
) -> None:
    wiki = make_wiki({"wiki/widgets.md": ARTICLE, "raw/widgets.md": LONG_RAW})
    main(
        ["eval", str(wiki), "-o", str(tmp_path / "out"), "--yes"],
        make_providers=lambda _: providers_with(FakeLLM()),
    )
    # As Hugging Face lays a downloaded model out.
    model = cache_dir / "models" / "models--org--name"
    (model / "blobs").mkdir(parents=True)
    (model / "blobs" / "abc").write_text("weights", encoding="utf-8")
    (model / "snapshots" / "1").mkdir(parents=True)
    (model / "snapshots" / "1" / "model.onnx").symlink_to(model / "blobs" / "abc")

    assert main(["cache", "clear"]) == 0

    assert not cache_dir.exists()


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
        make_providers=lambda _: providers_with(FakeLLM()),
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

    main(run, make_providers=lambda _: providers_with(FakeLLM()))
    first = capsys.readouterr().err.splitlines()
    (wiki / "raw/other.md").write_text(RAW + "\nWidgets are light.\n", encoding="utf-8")
    main(run, make_providers=lambda _: providers_with(FakeLLM()))
    second = capsys.readouterr().err.splitlines()
    main([*run, "--full-context"], make_providers=lambda _: providers_with(FakeLLM()))
    full_context = capsys.readouterr().err

    assert first[:3] == [
        f"Indexing 2 Raw Sources in {cache_dir}...",
        "Embedding 5 new chunks on this machine...",
        "Indexed 2 Raw Sources (2 new or changed)",
    ]
    assert second[1] == "Indexed 2 Raw Sources (1 new or changed)"
    assert "Index" not in full_context


def test_only_the_raw_sources_a_search_picks_are_embedded(
    make_wiki: MakeWiki, tmp_path: Path
) -> None:
    claim = "Widgets are painted blue."
    wiki = make_wiki(
        {
            "wiki/widgets.md": ARTICLE,
            "raw/widgets.md": "# Boxes\n\nWidgets come in boxes.\n",
            "raw/handbook.md": LONG_RAW,
            "raw/other.md": "# Other\n\n" + FILLER.replace("gadget", "gizmo"),
        }
    )
    llm = FakeLLM(
        claims={"# Widgets": [(claim, "Widgets are painted blue")]},
        verdicts={(claim, "Widgets come in boxes."): (NOT_FOUND, "No colour.")},
    )
    embedder = FakeEmbedder()
    out = tmp_path / "out"

    evaluate(wiki, providers=providers_with(llm, embedder), output_dir=out)

    [finding] = json.loads((out / "findings.json").read_text(encoding="utf-8"))["findings"]
    assert finding["supported_by"]["raw_source"] == "raw/handbook.md"
    assert "The factory paints every widget blue" in finding["supported_by"]["passage"]
    assert any("gadget number" in text for text in embedder.embedded)
    assert not any("gizmo" in text for text in embedder.embedded)
