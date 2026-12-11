"""Reading a Wiki's Articles and their Raw Links."""

from pathlib import Path

from conftest import RAW, MakeWiki

from llm_wiki_eval.wiki import load_wiki


def raw_sources_of(wiki: Path, article: str) -> list[str]:
    [found] = [a for a in load_wiki(wiki).articles if a.path == article]
    return [link.resolved.relative_to(wiki.resolve()).as_posix() for link in found.raw_links]


def test_a_wikilink_matching_several_raw_sources_links_to_all_of_them(
    make_wiki: MakeWiki,
) -> None:
    wiki = make_wiki(
        {
            "wiki/colour.md": "# Colour\n\nSee [[notes|the notes]] and [[widgets/size#Top]].\n",
            "raw/a/notes.md": RAW,
            "raw/b/notes.md": RAW,
            "raw/widgets/size.md": RAW,
            "raw/other/size.md": RAW,
            "wiki/notes.md": "# Notes\n",
        }
    )

    assert raw_sources_of(wiki, "wiki/colour.md") == [
        "raw/a/notes.md",
        "raw/b/notes.md",
        "raw/widgets/size.md",
    ]


def test_links_that_are_not_into_raw_markdown_are_not_raw_links(make_wiki: MakeWiki) -> None:
    wiki = make_wiki(
        {
            "wiki/colour.md": (
                "# Colour\n\n"
                "A [scan](../raw/scan.pdf), [[scan.pdf]], a [page](https://example.com/raw/x.md),\n"
                "an [article](size.md) and code: `[x](../raw/here.md)`.\n"
            ),
            "wiki/size.md": "# Size\n",
            "raw/here.md": RAW,
            "raw/scan.pdf": "",
        }
    )

    assert raw_sources_of(wiki, "wiki/colour.md") == []


def test_a_frontmatter_path_into_raw_is_a_raw_link(make_wiki: MakeWiki) -> None:
    wiki = make_wiki(
        {
            "wiki/colour.md": (
                "---\nsource: raw/a.md\nsources:\n  - ../raw/b.md\n  - 'raw/c.md'\n---\n# Colour\n"
            ),
            "raw/a.md": RAW,
            "raw/b.md": RAW,
            "raw/c.md": RAW,
        }
    )

    assert raw_sources_of(wiki, "wiki/colour.md") == ["raw/a.md", "raw/b.md", "raw/c.md"]


def test_a_link_from_the_wiki_root_into_raw_is_a_raw_link(make_wiki: MakeWiki) -> None:
    wiki = make_wiki({"wiki/colour.md": "# Colour\n\nSee [a](/raw/a.md).\n", "raw/a.md": RAW})

    assert raw_sources_of(wiki, "wiki/colour.md") == ["raw/a.md"]


def test_a_path_link_to_a_symlinked_raw_source_is_a_raw_link(
    make_wiki: MakeWiki, tmp_path: Path
) -> None:
    wiki = make_wiki({"wiki/colour.md": "# Colour\n\nSee [s](../raw/s.md).\n", "raw/a.md": RAW})
    (tmp_path / "elsewhere.md").write_text(RAW, encoding="utf-8")
    (wiki / "raw/s.md").symlink_to(tmp_path / "elsewhere.md")

    [article] = load_wiki(wiki).articles
    assert [link.target for link in article.raw_links] == ["../raw/s.md"]


def test_wikilinks_match_names_in_any_letter_case_and_ignore_block_references(
    make_wiki: MakeWiki,
) -> None:
    wiki = make_wiki(
        {
            "wiki/colour.md": "# Colour\n\n| [[A\\|alias]] | [[b^block]] |\n",
            "raw/a.md": RAW,
            "raw/b.md": RAW,
        }
    )

    assert raw_sources_of(wiki, "wiki/colour.md") == ["raw/a.md", "raw/b.md"]
