"""`check` through the application entry point."""

import hashlib
import json
from pathlib import Path
from typing import Any

import pytest
from conftest import RAW, MakeWiki

from llm_wiki_eval.cli import CheckError, check


def findings_in(output_dir: Path) -> list[dict[str, Any]]:
    return json.loads((output_dir / "findings.json").read_text(encoding="utf-8"))["findings"]


def test_reports_an_article_with_no_raw_field(make_wiki: MakeWiki, tmp_path: Path) -> None:
    wiki = make_wiki({"wiki/widgets/colour.md": "# Colour\n\nWidgets are blue.\n"})
    out = tmp_path / "out"

    check(wiki, output_dir=out)

    assert findings_in(out) == [
        {
            "type": "structural_defect",
            "defect": "missing_raw_field",
            "location": {"article": "wiki/widgets/colour.md", "line": None},
            "evidence": None,
        }
    ]


def article(raw_field: str) -> str:
    return f"# Colour\n\n> Sources: Example, 2026-01-01\n{raw_field}\n\nWidgets are blue.\n"


def test_reports_a_raw_link_to_a_nonexistent_raw_source(
    make_wiki: MakeWiki, tmp_path: Path
) -> None:
    wiki = make_wiki(
        {
            "wiki/widgets/colour.md": article(
                "> Raw: [here](../../raw/widgets/here.md); [gone](../../raw/widgets/gone.md)"
            ),
            "raw/widgets/here.md": RAW,
        }
    )
    out = tmp_path / "out"

    check(wiki, output_dir=out)

    assert findings_in(out) == [
        {
            "type": "structural_defect",
            "defect": "broken_raw_link",
            "location": {"article": "wiki/widgets/colour.md", "line": 4},
            "evidence": "../../raw/widgets/gone.md",
        }
    ]


def test_reports_nothing_for_a_wiki_with_working_raw_links(
    make_wiki: MakeWiki, tmp_path: Path
) -> None:
    wiki = make_wiki(
        {
            "wiki/index.md": "# Knowledge Base Index\n",
            "wiki/log.md": "# Wiki Log\n",
            "wiki/widgets/colour.md": article("> Raw: [here](../../raw/widgets/here.md)"),
            "raw/widgets/here.md": RAW,
        }
    )
    out = tmp_path / "out"

    check(wiki, output_dir=out)

    assert findings_in(out) == []


def test_archived_articles_need_no_raw_field(make_wiki: MakeWiki, tmp_path: Path) -> None:
    wiki = make_wiki(
        {"wiki/widgets/answer.md": "# Answer\n\n> Archived: 2026-01-03\n\nWidgets are blue.\n"}
    )
    out = tmp_path / "out"

    check(wiki, output_dir=out)

    assert findings_in(out) == []


def test_a_raw_line_outside_the_metadata_header_is_not_a_raw_field(
    make_wiki: MakeWiki, tmp_path: Path
) -> None:
    link = "> Raw: [here](../../raw/widgets/here.md)"
    wiki = make_wiki(
        {
            "wiki/widgets/body.md": f"# Body\n\nSome text.\n\n{link}\n",
            "wiki/widgets/fence.md": f"# Fence\n\n```\n{link}\n```\n",
            "raw/widgets/here.md": RAW,
        }
    )
    out = tmp_path / "out"

    check(wiki, output_dir=out)

    assert [(f["location"]["article"], f["defect"]) for f in findings_in(out)] == [
        ("wiki/widgets/body.md", "missing_raw_field"),
        ("wiki/widgets/fence.md", "missing_raw_field"),
    ]


def broken_wiki(make_wiki: MakeWiki) -> Path:
    return make_wiki(
        {
            "wiki/widgets/colour.md": article("> Raw: [gone](../../raw/widgets/gone.md)"),
            "wiki/widgets/size.md": "# Size\n\nWidgets are small.\n",
        }
    )


def test_report_is_readable_on_its_own(make_wiki: MakeWiki, tmp_path: Path) -> None:
    wiki = broken_wiki(make_wiki)
    out = tmp_path / "out"

    check(wiki, output_dir=out)

    report = (out / "report.md").read_text(encoding="utf-8")
    assert f"Wiki: `{wiki}`" in report
    assert "Articles checked: 2" in report
    assert "| Structural Defect: broken Raw Link | 1 |" in report
    assert "| Structural Defect: missing Raw field | 1 |" in report
    assert (
        "### wiki/widgets/colour.md\n\n"
        "- **Structural Defect: broken Raw Link** (line 4): "
        "`../../raw/widgets/gone.md` points to no existing Raw Source."
    ) in report
    assert (
        "### wiki/widgets/size.md\n\n"
        "- **Structural Defect: missing Raw field**: "
        "the Article cannot be verified against any Raw Source."
    ) in report


def test_report_says_so_when_there_are_no_findings(make_wiki: MakeWiki, tmp_path: Path) -> None:
    wiki = make_wiki({})
    out = tmp_path / "out"

    check(wiki, output_dir=out)

    assert "No findings." in (out / "report.md").read_text(encoding="utf-8")


def test_findings_file_records_its_schema_version(make_wiki: MakeWiki, tmp_path: Path) -> None:
    wiki = broken_wiki(make_wiki)
    out = tmp_path / "out"

    check(wiki, output_dir=out)

    document = json.loads((out / "findings.json").read_text(encoding="utf-8"))
    assert document["schema_version"] == 1
    assert document["articles_checked"] == 2


def tree_hash(root: Path) -> str:
    digest = hashlib.sha256()
    for path in sorted(root.rglob("*")):
        digest.update(path.relative_to(root).as_posix().encode() + b"\0")
        if path.is_file():
            digest.update(path.read_bytes() + b"\0")
    return digest.hexdigest()


def test_leaves_the_wiki_unchanged(make_wiki: MakeWiki, tmp_path: Path) -> None:
    wiki = broken_wiki(make_wiki)
    before = tree_hash(wiki)

    check(wiki, output_dir=tmp_path / "out")

    assert tree_hash(wiki) == before


@pytest.mark.parametrize("inside", ["", "report", "wiki/report"])
def test_refuses_to_write_reports_inside_the_wiki(make_wiki: MakeWiki, inside: str) -> None:
    wiki = broken_wiki(make_wiki)
    before = tree_hash(wiki)

    with pytest.raises(CheckError, match="inside the Wiki"):
        check(wiki, output_dir=wiki / inside)

    assert tree_hash(wiki) == before


def test_rejects_a_folder_that_is_not_a_wiki(tmp_path: Path) -> None:
    with pytest.raises(CheckError, match="no wiki/ directory"):
        check(tmp_path, output_dir=tmp_path.parent / "out")


def test_refuses_an_output_directory_inside_the_target_of_a_symlinked_wiki_folder(
    make_wiki: MakeWiki, tmp_path: Path
) -> None:
    wiki = make_wiki({})
    elsewhere = tmp_path / "elsewhere"
    elsewhere.mkdir()
    (wiki / "wiki").rmdir()
    (wiki / "wiki").symlink_to(elsewhere)

    with pytest.raises(CheckError, match="inside the Wiki"):
        check(wiki, output_dir=elsewhere / "report")

    assert list(elsewhere.iterdir()) == []


def test_refuses_the_wiki_spelled_in_another_letter_case(make_wiki: MakeWiki) -> None:
    wiki = broken_wiki(make_wiki)
    shouted = wiki.parent / wiki.name.upper()
    if not shouted.exists():
        pytest.skip("filesystem is case-sensitive")
    before = tree_hash(wiki)

    with pytest.raises(CheckError, match="inside the Wiki"):
        check(wiki, output_dir=shouted / "report")

    assert tree_hash(wiki) == before


@pytest.mark.parametrize("name", ["report.md", "findings.json"])
def test_never_writes_through_a_link_into_the_wiki(
    make_wiki: MakeWiki, tmp_path: Path, name: str
) -> None:
    wiki = broken_wiki(make_wiki)
    out = tmp_path / "out"
    out.mkdir()
    (out / name).symlink_to(wiki / "wiki/widgets/size.md")
    before = tree_hash(wiki)

    check(wiki, output_dir=out)

    assert tree_hash(wiki) == before
    assert not (out / name).is_symlink()


def test_a_fence_inside_the_metadata_header_does_not_end_it(
    make_wiki: MakeWiki, tmp_path: Path
) -> None:
    header = "> Sources: Example\n```\ncode\n```\n> Raw: [here](../../raw/widgets/here.md)\n"
    wiki = make_wiki(
        {"wiki/widgets/colour.md": f"# Colour\n\n{header}", "raw/widgets/here.md": RAW}
    )
    out = tmp_path / "out"

    check(wiki, output_dir=out)

    assert findings_in(out) == []


def test_ignores_a_folder_named_like_an_article(make_wiki: MakeWiki, tmp_path: Path) -> None:
    wiki = make_wiki({"wiki/widgets/folder.md/notes.txt": "not an Article"})

    assert check(wiki, output_dir=tmp_path / "out").articles_checked == 0


def test_names_the_article_that_is_not_utf8(make_wiki: MakeWiki, tmp_path: Path) -> None:
    wiki = make_wiki({"wiki/widgets/latin.md": ""})
    (wiki / "wiki/widgets/latin.md").write_bytes(b"# Caf\xe9\n")

    with pytest.raises(CheckError, match=r"latin\.md is not UTF-8"):
        check(wiki, output_dir=tmp_path / "out")
