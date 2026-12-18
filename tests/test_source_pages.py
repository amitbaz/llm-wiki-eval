"""Following a link from an Article through a source page to its Raw Source (docs/adr/0012)."""

import json
from pathlib import Path
from typing import Any

from conftest import RAW, MakeWiki

from llm_wiki_eval.cli import check
from llm_wiki_eval.wiki import load_wiki


def raw_links_of(wiki: Path, article: str) -> list[tuple[str, int, str]]:
    [found] = [a for a in load_wiki(wiki).articles if a.path == article]
    return [
        (link.target, link.line, link.resolved.relative_to(wiki.resolve()).as_posix())
        for link in found.raw_links
    ]


def source_page_names_in_text(raw: str) -> str:
    """A source page that names its Raw Source in plain text, as better-second-brain writes it."""
    return (
        "# Source: Widgets\n\n"
        "- **Citation / URL:** https://example.com/widgets\n"
        f"- **Raw file:** `{raw}`\n\n"
        "## Key claims\n\n- Widgets are blue.\n"
    )


def source_page_in_frontmatter(raw: str) -> str:
    """A source page that names its Raw Source in frontmatter, as llm-wiki-agent writes it."""
    return (
        "---\ntitle: Widgets\ntype: source\n"
        f"source_file: {raw}\n---\n\n## Summary\n\nWidgets are blue.\n"
    )


def test_a_wikilink_to_a_source_page_is_a_raw_link_to_its_raw_source(
    make_wiki: MakeWiki,
) -> None:
    wiki = make_wiki(
        {
            "wiki/concepts/colour.md": "# Colour\n\nWidgets are blue ([[sources/widgets]]).\n",
            "wiki/sources/widgets.md": source_page_names_in_text("raw/widgets.md"),
            "raw/widgets.md": RAW,
        }
    )

    assert raw_links_of(wiki, "wiki/concepts/colour.md") == [
        ("[[sources/widgets]]", 3, "raw/widgets.md")
    ]


def test_a_source_page_may_name_its_raw_source_under_other_folders(make_wiki: MakeWiki) -> None:
    """better-second-brain writes the path from its own repository, such as `bench/raw/x.md`."""
    wiki = make_wiki(
        {
            "wiki/concepts/colour.md": "# Colour\n\nSee [[sources/widgets|widgets]].\n",
            "wiki/sources/widgets.md": source_page_names_in_text("benchmark/large/raw/widgets.md"),
            "raw/widgets.md": RAW,
        }
    )

    assert raw_links_of(wiki, "wiki/sources/widgets.md") == [
        ("benchmark/large/raw/widgets.md", 4, "raw/widgets.md")
    ]
    assert raw_links_of(wiki, "wiki/concepts/colour.md") == [
        ("[[sources/widgets|widgets]]", 3, "raw/widgets.md")
    ]


def test_a_source_page_named_in_frontmatter_is_followed_by_slug_wikilink_and_path_link(
    make_wiki: MakeWiki,
) -> None:
    wiki = make_wiki(
        {
            "wiki/concepts/Colour.md": (
                "# Colour\n\nSee [[widgets]] and [the source](../sources/widgets.md).\n"
            ),
            "wiki/sources/widgets.md": source_page_in_frontmatter("raw/widgets.md"),
            "raw/widgets.md": RAW,
        }
    )

    assert raw_links_of(wiki, "wiki/sources/widgets.md") == [
        ("raw/widgets.md", 4, "raw/widgets.md")
    ]
    assert raw_links_of(wiki, "wiki/concepts/Colour.md") == [
        ("[[widgets]]", 3, "raw/widgets.md"),
        ("../sources/widgets.md", 3, "raw/widgets.md"),
    ]


def test_a_sources_list_in_frontmatter_names_source_pages_by_slug(make_wiki: MakeWiki) -> None:
    """llm-wiki-agent lists the slugs of the source pages that inform a page."""
    wiki = make_wiki(
        {
            "wiki/concepts/colour.md": (
                '---\ntitle: Colour\nsources: [widgets, "gadgets"]\n---\n\n# Colour\n'
            ),
            "wiki/concepts/size.md": "---\nsources:\n  - '[[widgets]]'\n---\n\n# Size\n",
            "wiki/sources/widgets.md": source_page_in_frontmatter("raw/widgets.md"),
            "wiki/sources/gadgets.md": source_page_in_frontmatter("raw/gadgets.md"),
            "raw/widgets.md": RAW,
            "raw/gadgets.md": RAW,
        }
    )

    assert raw_links_of(wiki, "wiki/concepts/colour.md") == [
        ("widgets", 3, "raw/widgets.md"),
        ("gadgets", 3, "raw/gadgets.md"),
    ]
    assert raw_links_of(wiki, "wiki/concepts/size.md") == [("[[widgets]]", 3, "raw/widgets.md")]


def test_only_a_page_in_the_sources_folder_is_a_source_page(make_wiki: MakeWiki) -> None:
    wiki = make_wiki(
        {
            "wiki/concepts/colour.md": "# Colour\n\nSee [[notes/widgets]].\n",
            "wiki/notes/widgets.md": source_page_names_in_text("raw/widgets.md"),
            "raw/widgets.md": RAW,
        }
    )

    assert raw_links_of(wiki, "wiki/notes/widgets.md") == []
    assert raw_links_of(wiki, "wiki/concepts/colour.md") == []


def test_a_page_that_names_several_raw_sources_is_not_a_source_page(make_wiki: MakeWiki) -> None:
    wiki = make_wiki(
        {
            "wiki/concepts/colour.md": "# Colour\n\nSee [[sources/both]].\n",
            "wiki/sources/both.md": "# Both\n\nFrom `raw/widgets.md` and `raw/gadgets.md`.\n",
            "raw/widgets.md": RAW,
            "raw/gadgets.md": RAW,
        }
    )

    assert raw_links_of(wiki, "wiki/sources/both.md") == []
    assert raw_links_of(wiki, "wiki/concepts/colour.md") == []


def test_a_source_page_must_name_its_raw_source_by_path_not_file_name(
    make_wiki: MakeWiki,
) -> None:
    wiki = make_wiki(
        {
            "wiki/concepts/colour.md": "# Colour\n\nSee [[sources/widgets]].\n",
            "wiki/sources/widgets.md": "# Widgets\n\nSummarises widgets.md and rawwidgets.md.\n",
            "raw/widgets.md": RAW,
        }
    )

    assert raw_links_of(wiki, "wiki/concepts/colour.md") == []


def test_an_ambiguous_wikilink_is_not_followed_to_a_source_page(make_wiki: MakeWiki) -> None:
    """`[[widgets]]` could mean the concept page as well as the source page."""
    wiki = make_wiki(
        {
            "wiki/concepts/colour.md": "# Colour\n\nSee [[widgets]].\n",
            "wiki/concepts/widgets.md": "# Widgets\n",
            "wiki/sources/widgets.md": source_page_names_in_text("raw/gadgets.md"),
            "raw/gadgets.md": RAW,
        }
    )

    assert raw_links_of(wiki, "wiki/concepts/colour.md") == []


def findings_in(output_dir: Path) -> list[dict[str, Any]]:
    return json.loads((output_dir / "findings.json").read_text(encoding="utf-8"))["findings"]


def test_check_finds_no_structural_defect_in_a_wiki_of_concept_and_source_pages(
    make_wiki: MakeWiki, tmp_path: Path
) -> None:
    wiki = make_wiki(
        {
            "wiki/concepts/colour.md": "# Colour\n\nWidgets are blue ([[sources/widgets]]).\n",
            "wiki/sources/widgets.md": source_page_names_in_text("raw/widgets.md"),
            "raw/widgets.md": RAW,
        }
    )
    out = tmp_path / "out"

    check(wiki, output_dir=out)

    assert findings_in(out) == []
