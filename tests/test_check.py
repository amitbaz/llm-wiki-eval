"""`check` through the application entry point."""

import json
from pathlib import Path
from typing import Any

import pytest
from conftest import RAW, MakeWiki, recorded_run, tree_hash

from llm_wiki_eval.cli import CheckError, check
from llm_wiki_eval.core import FindingsDocument
from llm_wiki_eval.wiki import Layout


def findings_in(output_dir: Path) -> list[dict[str, Any]]:
    return json.loads((output_dir / "findings.json").read_text(encoding="utf-8"))["findings"]


def test_reports_an_article_with_no_raw_link(make_wiki: MakeWiki, tmp_path: Path) -> None:
    wiki = make_wiki({"wiki/widgets/colour.md": "# Colour\n\nWidgets are blue.\n"})
    out = tmp_path / "out"

    check(wiki, output_dir=out)

    assert findings_in(out) == [
        {
            "type": "structural_defect",
            "defect": "no_raw_link",
            "location": {"path": "wiki/widgets/colour.md", "line": None},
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
            "location": {"path": "wiki/widgets/colour.md", "line": 4},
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


def test_archived_articles_need_no_raw_link(make_wiki: MakeWiki, tmp_path: Path) -> None:
    wiki = make_wiki(
        {"wiki/widgets/answer.md": "# Answer\n\n> Archived: 2026-01-03\n\nWidgets are blue.\n"}
    )
    out = tmp_path / "out"

    check(wiki, output_dir=out)

    assert findings_in(out) == []


def test_a_raw_line_outside_the_metadata_header_is_not_a_raw_field(
    make_wiki: MakeWiki, tmp_path: Path
) -> None:
    wiki = make_wiki(
        {
            "wiki/widgets/body.md": "# Body\n\nSome text.\n\n> Raw: [notes](../gone.md)\n",
            "wiki/widgets/fence.md": (
                "# Fence\n\n```\n> Raw: [here](../../raw/widgets/here.md)\n```\n"
            ),
            "raw/widgets/here.md": RAW,
        }
    )
    out = tmp_path / "out"

    check(wiki, output_dir=out)

    assert [(f["location"]["path"], f["defect"]) for f in findings_in(out)] == [
        ("wiki/widgets/body.md", "no_raw_link"),
        ("wiki/widgets/fence.md", "no_raw_link"),
        ("raw/widgets/here.md", "unreferenced_raw_source"),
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
    assert "| Structural Defect: no Raw Link | 1 |" in report
    assert (
        "### wiki/widgets/colour.md\n\n"
        "- **Structural Defect: broken Raw Link** (line 4): "
        "`../../raw/widgets/gone.md` points to no existing Raw Source."
    ) in report
    assert (
        "### wiki/widgets/size.md\n\n"
        "- **Structural Defect: no Raw Link**: "
        "the Article links to no Raw Source, so its Claims cannot be judged."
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
    assert document["schema_version"] == 9
    assert document["articles_checked"] == 2


def test_reports_say_which_version_wrote_them_and_when(make_wiki: MakeWiki, tmp_path: Path) -> None:
    wiki = broken_wiki(make_wiki)
    out = tmp_path / "out"

    with recorded_run() as run:
        check(wiki, output_dir=out)

    document = json.loads((out / "findings.json").read_text(encoding="utf-8"))
    run.is_in(document, (out / "report.md").read_text(encoding="utf-8"))


def test_findings_recorded_before_they_named_their_version_stay_readable() -> None:
    recorded = Path(__file__).parents[1] / "docs/results/sample-report/findings.json"

    document = FindingsDocument.model_validate_json(recorded.read_bytes())

    assert (document.schema_version, document.produced_by) == (8, None)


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


def test_a_body_link_into_raw_is_a_raw_link(make_wiki: MakeWiki, tmp_path: Path) -> None:
    wiki = make_wiki(
        {
            "wiki/widgets/colour.md": (
                "# Colour\n\nWidgets are blue ([source](../../raw/widgets/here.md)).\n"
            ),
            "raw/widgets/here.md": RAW,
        }
    )
    out = tmp_path / "out"

    check(wiki, output_dir=out)

    assert findings_in(out) == []


def test_reports_raw_field_links_that_resolve_outside_raw(
    make_wiki: MakeWiki, tmp_path: Path
) -> None:
    wiki = make_wiki(
        {
            "wiki/widgets/colour.md": article(
                "> Raw: [notes](../notes/gone.md); [size](size.md); "
                "[here](../../raw/widgets/here.md)"
            ),
            "wiki/widgets/size.md": article("> Raw: [here](../../raw/widgets/here.md)"),
            "raw/widgets/here.md": RAW,
        }
    )
    out = tmp_path / "out"

    check(wiki, output_dir=out)

    assert [(f["defect"], f["location"]["line"], f["evidence"]) for f in findings_in(out)] == [
        ("raw_link_outside_raw", 4, "../notes/gone.md"),
        ("raw_link_outside_raw", 4, "size.md"),
    ]


def test_reports_a_broken_body_link_into_raw(make_wiki: MakeWiki, tmp_path: Path) -> None:
    wiki = make_wiki(
        {
            "wiki/widgets/colour.md": (
                "# Colour\n\nBlue, per [here](../../raw/widgets/here.md#top).\n\n"
                "Small, per [gone][1].\n\n[1]: <../../raw/widgets/gone%20away.md>\n"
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
            "location": {"path": "wiki/widgets/colour.md", "line": 7},
            "evidence": "<../../raw/widgets/gone%20away.md>",
        }
    ]


def test_reports_broken_raw_links_with_brackets_or_in_angle_brackets(
    make_wiki: MakeWiki, tmp_path: Path
) -> None:
    wiki = make_wiki(
        {
            "wiki/colour.md": (
                "# Colour\n\n> Raw: <../notes/out.md>\n\n"
                "Blue, per <../raw/gone.md>.\nSmall, per [gone](../raw/gone(1).md).\n"
            ),
        }
    )
    out = tmp_path / "out"

    check(wiki, output_dir=out)

    assert [(f["defect"], f["location"]["line"], f["evidence"]) for f in findings_in(out)] == [
        ("raw_link_outside_raw", 3, "<../notes/out.md>"),
        ("broken_raw_link", 5, "<../raw/gone.md>"),
        ("broken_raw_link", 6, "../raw/gone(1).md"),
    ]


def test_a_frontmatter_wikilink_to_a_raw_source_is_a_raw_link(
    make_wiki: MakeWiki, tmp_path: Path
) -> None:
    wiki = make_wiki(
        {
            "wiki/colour.md": '---\nsources: ["[[here]]"]\n---\n# Colour\n\nWidgets are blue.\n',
            "raw/widgets/here.md": RAW,
        }
    )
    out = tmp_path / "out"

    check(wiki, output_dir=out)

    assert findings_in(out) == []


def test_a_broken_wikilink_is_not_reported_as_a_broken_raw_link(
    make_wiki: MakeWiki, tmp_path: Path
) -> None:
    wiki = make_wiki({"wiki/colour.md": "# Colour\n\nSee [[gone]].\n"})
    out = tmp_path / "out"

    check(wiki, output_dir=out)

    assert [f["defect"] for f in findings_in(out)] == ["no_raw_link"]


def test_reads_raw_and_wiki_folders_with_other_names(tmp_path: Path) -> None:
    wiki = tmp_path / "my-wiki"
    for name, content in {
        "pages/colour.md": "# Colour\n\nBlue ([here](../sources/here.md)), see [[size]].\n",
        "pages/size.md": "# Size\n\nSmall ([gone](../sources/gone.md)).\n",
        "sources/here.md": RAW,
        "sources/size.md": RAW,
    }.items():
        (wiki / name).parent.mkdir(parents=True, exist_ok=True)
        (wiki / name).write_text(content, encoding="utf-8")
    out = tmp_path / "out"

    check(wiki, output_dir=out, layout=Layout(wiki_dir=Path("pages"), raw_dir=Path("sources")))

    assert [(f["location"]["path"], f["defect"]) for f in findings_in(out)] == [
        ("pages/size.md", "broken_raw_link")
    ]


def test_refuses_to_write_reports_inside_a_renamed_raw_folder(
    make_wiki: MakeWiki, tmp_path: Path
) -> None:
    wiki = make_wiki({"sources/here.md": RAW})
    outside = tmp_path / "out-of-root"
    outside.mkdir()
    (wiki / "sources").rename(outside / "sources")
    (wiki / "sources").symlink_to(outside / "sources")

    with pytest.raises(CheckError, match="inside the Wiki"):
        check(wiki, output_dir=outside / "sources/report", layout=Layout(raw_dir=Path("sources")))


def test_names_the_missing_wiki_folder(make_wiki: MakeWiki, tmp_path: Path) -> None:
    wiki = make_wiki({})

    with pytest.raises(CheckError, match="no pages/ directory"):
        check(wiki, output_dir=tmp_path / "out", layout=Layout(wiki_dir=Path("pages")))


def test_reports_literals_not_found_verbatim_in_the_linked_raw_sources(
    make_wiki: MakeWiki, tmp_path: Path
) -> None:
    wiki = make_wiki(
        {
            "wiki/widgets/colour.md": article("> Raw: [here](../../raw/widgets/here.md)")
            + '\nSince 2026-01-02, 1,200 widgets are "painted a deep sky blue".\n',
            "raw/widgets/here.md": RAW + "\nThey are painted a deep sea blue.\n",
        }
    )
    out = tmp_path / "out"

    check(wiki, output_dir=out)

    assert [(f["defect"], f["location"]["line"], f["evidence"]) for f in findings_in(out)] == [
        ("literal_not_in_raw", 8, "2026-01-02"),
        ("literal_not_in_raw", 8, "1,200"),
        ("literal_not_in_raw", 8, "painted a deep sky blue"),
    ]


def test_literals_found_in_the_raw_source_body_are_not_reported(
    make_wiki: MakeWiki, tmp_path: Path
) -> None:
    wiki = make_wiki(
        {
            "wiki/widgets/colour.md": article("> Raw: [here](../../raw/widgets/here.md)")
            + '\nIn 2025, 3.5K widgets were "painted a deep sea blue".\n\n```\n2026-09-09\n```\n',
            "raw/widgets/here.md": RAW + "\nIn 2025, 3.5K were painted a deep sea blue.\n",
        }
    )
    out = tmp_path / "out"

    check(wiki, output_dir=out)

    assert findings_in(out) == []


def test_reports_raw_sources_no_article_links_to_unless_logged_as_no_material(
    make_wiki: MakeWiki, tmp_path: Path
) -> None:
    wiki = make_wiki(
        {
            "wiki/widgets/colour.md": article("> Raw: [here](../../raw/widgets/here.md)"),
            "wiki/widgets/size.md": "# Size\n\nSmall, per [[small]].\n",
            "wiki/log.md": (
                "# Wiki Log\n\n## [2026-01-03] ingest | no material: raw/widgets/thin.md\n"
                "- Disposition: No material\n\n"
                "```\n## [2026-01-04] ingest | no material: raw/widgets/orphan.md\n```\n"
            ),
            "raw/widgets/here.md": RAW,
            "raw/widgets/small.md": RAW,
            "raw/widgets/thin.md": RAW,
            "raw/widgets/orphan.md": RAW,
        }
    )
    out = tmp_path / "out"

    check(wiki, output_dir=out)

    assert findings_in(out) == [
        {
            "type": "structural_defect",
            "defect": "unreferenced_raw_source",
            "location": {"path": "raw/widgets/orphan.md", "line": None},
            "evidence": None,
        }
    ]


def dated(updated: str) -> str:
    return article(f"> Raw: [here](../../raw/widgets/here.md)\n> Updated: {updated}")


INDEX = """# Knowledge Base Index

## widgets

| Article | Summary | Updated |
|---------|---------|---------|
| [Colour](widgets/colour.md) | Colour of widgets | 2026-01-05 |
| [Size](widgets/size.md) | Size of widgets | 2026-01-04 |
| [Weight](widgets/weight.md) | Weight of widgets | 2026-01-04 |
"""


def test_reports_index_entries_that_drift_from_the_articles(
    make_wiki: MakeWiki, tmp_path: Path
) -> None:
    wiki = make_wiki(
        {
            "wiki/index.md": INDEX,
            "wiki/widgets/colour.md": dated("2026-01-05"),
            "wiki/widgets/size.md": dated("2026-01-06"),
            "wiki/widgets/shape.md": dated("2026-01-06"),
            "raw/widgets/here.md": RAW,
        }
    )
    out = tmp_path / "out"

    check(wiki, output_dir=out)

    assert findings_in(out) == [
        {
            "type": "structural_defect",
            "defect": "stale_index_date",
            "location": {"path": "wiki/index.md", "line": 8},
            "evidence": "widgets/size.md: index says 2026-01-04, Article says 2026-01-06",
        },
        {
            "type": "structural_defect",
            "defect": "index_entry_without_article",
            "location": {"path": "wiki/index.md", "line": 9},
            "evidence": "widgets/weight.md",
        },
        {
            "type": "structural_defect",
            "defect": "article_not_in_index",
            "location": {"path": "wiki/index.md", "line": None},
            "evidence": "wiki/widgets/shape.md",
        },
    ]


def test_checks_index_dates_only_where_the_wiki_records_them(
    make_wiki: MakeWiki, tmp_path: Path
) -> None:
    wiki = make_wiki(
        {
            "wiki/index.md": "# Index\n\n- [Colour](widgets/colour.md)\n- [[size]]\n",
            "wiki/widgets/colour.md": dated("2026-01-05"),
            "wiki/widgets/size.md": article("> Raw: [here](../../raw/widgets/here.md)"),
            "raw/widgets/here.md": RAW,
        }
    )
    out = tmp_path / "out"

    check(wiki, output_dir=out)

    assert findings_in(out) == []


def test_an_index_that_lists_no_articles_is_not_checked(
    make_wiki: MakeWiki, tmp_path: Path
) -> None:
    wiki = make_wiki(
        {
            "wiki/index.md": "# Index\n\nWelcome. See the [log](log.md).\n",
            "wiki/widgets/colour.md": dated("2026-01-05"),
            "raw/widgets/here.md": RAW,
        }
    )
    out = tmp_path / "out"

    check(wiki, output_dir=out)

    assert findings_in(out) == []


def test_an_index_whose_entries_all_point_to_missing_articles_is_still_checked(
    make_wiki: MakeWiki, tmp_path: Path
) -> None:
    wiki = make_wiki(
        {
            "wiki/index.md": "# Index\n\n- [Deleted](widgets/deleted.md)\n",
            "wiki/widgets/colour.md": dated("2026-01-05"),
            "raw/widgets/here.md": RAW,
        }
    )
    out = tmp_path / "out"

    check(wiki, output_dir=out)

    assert [(f["defect"], f["evidence"]) for f in findings_in(out)] == [
        ("index_entry_without_article", "widgets/deleted.md"),
        ("article_not_in_index", "wiki/widgets/colour.md"),
    ]


def test_reports_a_broken_raw_source_once_per_article(make_wiki: MakeWiki, tmp_path: Path) -> None:
    wiki = make_wiki(
        {
            "wiki/widgets/colour.md": article("> Raw: [gone](../../raw/widgets/gone.md)")
            + "\nBlue, per [gone](../../raw/widgets/gone.md).\n",
        }
    )
    out = tmp_path / "out"

    check(wiki, output_dir=out)

    assert [(f["defect"], f["location"]["line"]) for f in findings_in(out)] == [
        ("broken_raw_link", 4)
    ]


def test_names_the_index_that_is_not_utf8(make_wiki: MakeWiki, tmp_path: Path) -> None:
    wiki = make_wiki({})
    (wiki / "wiki/index.md").write_bytes(b"# Caf\xe9\n")

    with pytest.raises(CheckError, match=r"index\.md is not UTF-8"):
        check(wiki, output_dir=tmp_path / "out")
