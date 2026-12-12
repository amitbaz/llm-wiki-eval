"""`contradictions validate` and planting contradictions with `bench`, through the application entry
points."""

import json
from pathlib import Path
from typing import Any

import pytest
from conftest import MakeWiki, tree_hash
from test_bench import FILES

from llm_wiki_eval.cli import (
    InvalidContradictionsError,
    main,
    validate_contradictions,
)
from llm_wiki_eval.wiki import Layout

LID = "A green lid came with every press."
HANDLE = "Its handle is cut from oak."


def entry(**changes: Any) -> dict[str, Any]:
    return {
        "statement": LID,
        "article": "wiki/press/alpha.md",
        "after": "The trays are emptied weekly.",
        "supported_by": {"raw_source": "raw/press/one.md", "quote": "a green lid"},
        "contradicted_by": {"raw_source": "raw/press/two.md", "quote": "The lid is grey"},
        "proposed_by": {"model": "some-model-1", "effort": "high", "agent": "codex"},
        "verified_by": "human",
    } | changes


def handle(**changes: Any) -> dict[str, Any]:
    return (
        entry(
            statement=HANDLE,
            article="wiki/press/beta.md",
            after="Its belts are not waterproof.",
            supported_by={"raw_source": "raw/press/one.md", "quote": "an oak handle"},
            contradicted_by={"raw_source": "raw/press/two.md", "quote": "the handle is pine"},
        )
        | changes
    )


def write(path: Path, *entries: dict[str, Any]) -> Path:
    path.write_text(json.dumps({"schema_version": 1, "contradictions": entries}), encoding="utf-8")
    return path


def without(field: str) -> dict[str, Any]:
    return {name: value for name, value in handle().items() if name != field}


# --- The file ------------------------------------------------------------------------------------


def test_accepts_entries_whose_quotes_are_verbatim(make_wiki: MakeWiki, tmp_path: Path) -> None:
    wiki = make_wiki(FILES)
    before = tree_hash(wiki)

    document = validate_contradictions(
        wiki, write(tmp_path / "contradictions.json", entry(), handle(verified_by=None))
    )

    assert [each.statement for each in document.contradictions] == [LID, HANDLE]
    assert [each.verified_by for each in document.contradictions] == ["human", None]
    assert tree_hash(wiki) == before


ONE_QUOTE = {"raw_source": "raw/press/one.md", "quote": "an oak handle"}


@pytest.mark.parametrize(
    ("bad", "problem"),
    [
        (without("contradicted_by"), "contradicted_by"),
        (without("verified_by"), "verified_by"),
        (handle(statement=" "), "statement"),
        (handle(confidence=0.9), "confidence"),
        (handle(proposed_by={"agent": "codex"}), "proposed_by.model"),
        (handle(article="wiki/nowhere.md"), "wiki/nowhere.md is not an Article"),
        (
            handle(supported_by={"raw_source": "raw/press/one.md", "quote": "made of oak"}),
            "supported_by.quote is not verbatim in raw/press/one.md",
        ),
        (
            handle(contradicted_by={"raw_source": "raw/press/two.md", "quote": "a pine handle"}),
            "contradicted_by.quote is not verbatim in raw/press/two.md",
        ),
        (
            handle(contradicted_by={"raw_source": "raw/press/none.md", "quote": "pine"}),
            "raw/press/none.md is not a Raw Source",
        ),
        (
            handle(contradicted_by={"raw_source": "raw/press/three.md", "quote": "is pine"}),
            "wiki/press/beta.md has no Raw Link to raw/press/three.md",
        ),
        (handle(contradicted_by=ONE_QUOTE), "must be two different Raw Sources"),
        (handle(statement="In two.md the handle is oak."), "must not name its Raw Source"),
        (handle(statement="The handle is oak"), "statement must be"),
        (handle(statement="The handle is oak.\n\nIt is."), "statement must be"),
        (handle(statement="Apprentices must wear gloves."), "already in wiki/press/beta.md"),
        (handle(after="Belts are not waterproof."), "after is not verbatim in"),
        (handle(after="The"), "after is in wiki/press/beta.md more than once"),
        (handle(after="Its belts"), "after must end where a sentence"),
        (handle(after="# Beta press"), "after must end where a sentence"),
        (handle(after="Two says pine."), "is covered by a Status block"),
        (handle(after="The handle is made of oak."), "is covered by a Status block"),
    ],
)
def test_rejects_a_bad_entry_naming_it(
    make_wiki: MakeWiki, tmp_path: Path, bad: dict[str, Any], problem: str
) -> None:
    wiki = make_wiki({**FILES, "raw/press/three.md": "# Three\n\nThe handle is pine.\n"})

    with pytest.raises(InvalidContradictionsError) as caught:
        validate_contradictions(wiki, write(tmp_path / "contradictions.json", entry(), bad))

    found = "\n".join(caught.value.problems)
    assert "contradictions[1]" in found
    assert "contradictions[0]" not in found
    assert problem in found


def test_rejects_a_statement_given_twice(make_wiki: MakeWiki, tmp_path: Path) -> None:
    file = write(
        tmp_path / "contradictions.json", entry(), entry(after="The frame is made of steel.")
    )

    with pytest.raises(InvalidContradictionsError) as caught:
        validate_contradictions(make_wiki(FILES), file)

    assert caught.value.problems == (
        "contradictions[1]: the same statement for wiki/press/alpha.md is already in "
        "contradictions[0]",
    )


@pytest.mark.parametrize("content", [b"not json", b'{"schema_version": 1, "contradictions": []}'])
def test_rejects_a_file_that_holds_no_contradictions(
    make_wiki: MakeWiki, tmp_path: Path, content: bytes
) -> None:
    file = tmp_path / "contradictions.json"
    file.write_bytes(content)

    with pytest.raises(InvalidContradictionsError):
        validate_contradictions(make_wiki(FILES), file)


def test_paths_follow_the_folder_names_of_the_wiki(make_wiki: MakeWiki, tmp_path: Path) -> None:
    raw = (
        {"raw_source": "sources/a.md", "quote": "Red."},
        {
            "raw_source": "sources/b.md",
            "quote": "Blue.",
        },
    )
    wiki = make_wiki(
        {
            "pages/p.md": "# P\n\nIt is [old](../sources/a.md), or [new](../sources/b.md).\n",
            "sources/a.md": "Red.",
            "sources/b.md": "Blue.",
        }
    )
    file = write(
        tmp_path / "contradictions.json",
        entry(
            statement="It is red.",
            article="pages/p.md",
            after="or [new](../sources/b.md).",
            supported_by=raw[0],
            contradicted_by=raw[1],
        ),
    )

    document = validate_contradictions(
        wiki, file, layout=Layout(wiki_dir=Path("pages"), raw_dir=Path("sources"))
    )

    assert len(document.contradictions) == 1


def test_command_counts_the_entries_that_await_a_human(
    make_wiki: MakeWiki, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    file = write(tmp_path / "contradictions.json", entry(), handle(verified_by=None))

    status = main(["contradictions", "validate", str(make_wiki(FILES)), str(file)])

    assert status == 0
    assert "2 contradictions valid, 1 not verified by a human" in capsys.readouterr().out


def test_command_lists_every_problem_and_exits_1(
    make_wiki: MakeWiki, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    file = write(
        tmp_path / "contradictions.json", entry(after="Made up."), handle(after="Made up.")
    )

    status = main(["contradictions", "validate", str(make_wiki(FILES)), str(file)])

    error = capsys.readouterr().err
    assert status == 1
    assert "contradictions[0]" in error
    assert "contradictions[1]" in error
