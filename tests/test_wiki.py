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
