"""Reading a Wiki's Articles and their Raw Links."""

from pathlib import Path

import pytest
from conftest import RAW, MakeWiki

from llm_wiki_eval.wiki import StatusKind, load_wiki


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


STATUS_ARTICLE = """# Widgets

> Raw: [w](../raw/a.md)

Widgets are blue.
Some say green.

> **Status: Disputed**
> One source says blue, another green.

Widgets weigh 2 kg.

> **Status: Outdated** (2026-02-01)
> They weigh 3 kg now.

## Notes

> **Status: Disputed**
> Nothing above but a heading.

```
> **Status: Disputed**
```
"""


def test_exposes_status_blocks_with_their_lines_and_the_block_they_annotate(
    make_wiki: MakeWiki,
) -> None:
    wiki = make_wiki({"wiki/colour.md": STATUS_ARTICLE, "raw/a.md": RAW})

    [article] = load_wiki(wiki).articles

    assert [(block.kind, block.lines, block.annotated) for block in article.status_blocks] == [
        (StatusKind.DISPUTED, (8, 9), (5, 6)),
        (StatusKind.OUTDATED, (13, 14), (11, 11)),
        (StatusKind.DISPUTED, (18, 19), None),
    ]


def test_a_disputed_block_covers_itself_and_the_block_it_annotates(make_wiki: MakeWiki) -> None:
    wiki = make_wiki({"wiki/colour.md": STATUS_ARTICLE, "raw/a.md": RAW})

    [article] = load_wiki(wiki).articles

    assert [line for line in range(1, 25) if article.disputed(line)] == [5, 6, 7, 8, 9, 18, 19]


def test_a_status_block_under_the_metadata_header_or_code_annotates_nothing(
    make_wiki: MakeWiki,
) -> None:
    article = (
        "# Widgets\n\n> Raw: [w](../raw/a.md)\n\n> **Status: Disputed**\n> Blue or green.\n\n"
        "```\ncode\n```\n> **Status: Outdated**\n> Old.\n"
    )
    wiki = make_wiki({"wiki/colour.md": article, "raw/a.md": RAW})

    [article_read] = load_wiki(wiki).articles

    assert [(block.lines, block.annotated) for block in article_read.status_blocks] == [
        ((5, 6), None),
        ((11, 12), None),
    ]


def links_in(make_wiki: MakeWiki, article: str) -> list[str]:
    """The Raw Links of an Article, as written, in a Wiki with the Raw Source `raw/a.md`."""
    wiki = make_wiki({"wiki/colour.md": article, "raw/a.md": RAW})
    [found] = load_wiki(wiki).articles
    return [link.target for link in found.raw_links]


@pytest.mark.parametrize("link", ["[a](../raw/a.md)", "[[a]]"])
@pytest.mark.parametrize(
    "hidden",
    [
        "Text.\n\n    {}\n",
        "Text.\n\n\t{}\n",
        "- Item\n\n      {}\n",
        "- Item\n\n  ```\n  {}\n  ```\n",
        "<!-- {} -->\n",
        "Text <!-- {} --> text.\n",
        "Text <!-- one\n{}\ntwo --> text.\n",
        "<!--\n\n{}\n\n-->\n",
        "> <!--\n>\n> {}\n>\n> -->\n",
        "<!-- never closed\n\n{}\n",
    ],
)
def test_links_in_code_blocks_and_html_comments_are_not_raw_links(
    make_wiki: MakeWiki, hidden: str, link: str
) -> None:
    assert links_in(make_wiki, "# Colour\n\n" + hidden.format(link)) == []


@pytest.mark.parametrize(
    "shown",
    [
        "- Item\n\n    {}\n",
        "- Item\n    - {}\n",
        "Text\n    {}\n",
        "Open with `<!--` and {} close with `-->`.\n",
        "```\n<!--\n```\n\n{}\n\n```\n-->\n```\n",
        "- ```\n  <!--\n  ```\n\n{}\n\n<!-- note -->\n",
        "<!-- before --> {} <!-- after -->\n",
        "Code `over\na line <!-- break` and {} -->\n",
        "Escaped \\<!-- {} -->\n",
        "A stray <!-- opener.\n\n{}\n\n<!-- note -->\n",
    ],
)
@pytest.mark.parametrize(
    ("link", "target"), [("[a](../raw/a.md)", "../raw/a.md"), ("[[a]]", "[[a]]")]
)
def test_links_beside_code_and_html_comments_are_raw_links(
    make_wiki: MakeWiki, shown: str, link: str, target: str
) -> None:
    assert links_in(make_wiki, "# Colour\n\n" + shown.format(link)) == [target]


def test_html_comments_and_code_do_not_shift_the_lines_of_raw_links(make_wiki: MakeWiki) -> None:
    article = "---\ntags:\n    - '[[a]]'\n---\n# C\n\n<!-- one\ntwo -->\n\n    code\n\n[[a]]\n"
    wiki = make_wiki({"wiki/colour.md": article, "raw/a.md": RAW})

    [found] = load_wiki(wiki).articles

    assert [link.line for link in found.raw_links] == [3, 12]


def test_a_commented_out_raw_field_link_is_not_a_raw_link(make_wiki: MakeWiki) -> None:
    header = "> Raw: <!-- [old](../raw/old.md) --> [a](../raw/a.md)\n"

    assert links_in(make_wiki, "# Colour\n\n" + header) == ["../raw/a.md"]


@pytest.mark.parametrize(
    ("article", "raw_source"),
    [
        ("[a](../raw/a(1).md)", "raw/a(1).md"),
        ("[a](../raw/a(b(1)).md)", "raw/a(b(1)).md"),
        ('[a](../raw/a(1).md "Title (old)")', "raw/a(1).md"),
        ("([a](../raw/a.md))", "raw/a.md"),
        ("([a](../raw/a(1).md#top))", "raw/a(1).md"),
        ("[a](<../raw/a(1).md>)", "raw/a(1).md"),
        ("[a][1]\n\n[1]: ../raw/a(1).md", "raw/a(1).md"),
        ("<../raw/a.md>", "raw/a.md"),
        ("</raw/a(1).md#top>", "raw/a(1).md"),
        ("> Raw: [a](../raw/a(b(1)).md)", "raw/a(b(1)).md"),
        ("> Raw: <../raw/a.md>", "raw/a.md"),
        ("> Raw: </raw/a.md>", "raw/a.md"),
        ("> Raw: [a](<../raw/a(1).md>)", "raw/a(1).md"),
        ("> Raw: [a](<../raw/a.md>)", "raw/a.md"),
        ("[^1]: ([a](../raw/a.md))", "raw/a.md"),
    ],
)
def test_path_links_with_brackets_or_in_angle_brackets_are_raw_links(
    make_wiki: MakeWiki, article: str, raw_source: str
) -> None:
    wiki = make_wiki(
        {
            "wiki/colour.md": f"# Colour\n\n{article}\n",
            "raw/a.md": RAW,
            "raw/a(1).md": RAW,
            "raw/a(b(1)).md": RAW,
        }
    )

    assert raw_sources_of(wiki, "wiki/colour.md") == [raw_source]


def test_a_raw_field_gives_every_link_it_holds(make_wiki: MakeWiki) -> None:
    field = "> Raw: [a](../raw/a.md); [b](../raw/b(1).md); <../raw/c.md>\n"
    wiki = make_wiki(
        {
            "wiki/colour.md": "# Colour\n\n" + field,
            "raw/a.md": RAW,
            "raw/b(1).md": RAW,
            "raw/c.md": RAW,
        }
    )

    assert raw_sources_of(wiki, "wiki/colour.md") == ["raw/a.md", "raw/b(1).md", "raw/c.md"]


def test_frontmatter_paths_may_hold_brackets(make_wiki: MakeWiki) -> None:
    article = "---\nsource: raw/a(1).md\nsources: [../raw/a(b(1)).md, 'raw/a.md']\n---\n# Colour\n"
    wiki = make_wiki(
        {
            "wiki/colour.md": article,
            "raw/a.md": RAW,
            "raw/a(1).md": RAW,
            "raw/a(b(1)).md": RAW,
        }
    )

    assert raw_sources_of(wiki, "wiki/colour.md") == ["raw/a(1).md", "raw/a(b(1)).md", "raw/a.md"]


@pytest.mark.parametrize(
    "text",
    [
        "<https://example.com/raw/a.md>",
        "> Raw: <https://example.com/raw/a.md>",
        "`<../raw/a.md>`",
        "<em>raw/a.md</em>",
        r"[a](../raw/a\(1\).md)",
    ],
)
def test_other_text_in_angle_brackets_and_escaped_brackets_are_not_raw_links(
    make_wiki: MakeWiki, text: str
) -> None:
    assert links_in(make_wiki, f"# Colour\n\n{text}\n") == []


def test_the_index_reads_links_as_articles_do(make_wiki: MakeWiki) -> None:
    index = (
        "# Index\n\n<!-- [old](old.md) -->\n\n    [code](code.md)\n\n"
        "- <colour.md>\n- [Size](size(1).md)\n- [Gone](gone(1).md)\n"
    )
    wiki = make_wiki(
        {"wiki/index.md": index, "wiki/colour.md": "# Colour\n", "wiki/size(1).md": "# Size\n"}
    )

    found = load_wiki(wiki).index

    assert found is not None
    assert [(entry.target, entry.line, entry.article) for entry in found.entries] == [
        ("<colour.md>", 7, "wiki/colour.md"),
        ("size(1).md", 8, "wiki/size(1).md"),
        ("gone(1).md", 9, None),
    ]


@pytest.mark.parametrize(
    ("field", "targets"),
    [
        ("[a](../raw/a.md 'x ('); [b](../raw/b.md)", ["../raw/a.md", "../raw/b.md"]),
        ("[a](../raw/a.md#s(); [b](../raw/b.md)", ["../raw/a.md", "../raw/b.md"]),
        ("[a](../out/a.md 'x (')", ["../out/a.md"]),
        ("[a](../raw/a(1.md)", ["../raw/a(1.md"]),
        ("([a.md](../raw/a.md); [b.md](../raw/b.md))", ["../raw/a.md", "../raw/b.md"]),
        ("[a](../raw/my notes.md)", ["../raw/my notes.md"]),
        (r"[a](../raw/a\(1\).md)", []),
    ],
)
def test_a_raw_field_link_ends_where_its_path_does(
    make_wiki: MakeWiki, field: str, targets: list[str]
) -> None:
    assert links_in(make_wiki, f"# Colour\n\n> Raw: {field}\n") == targets


def test_a_body_link_with_an_unclosed_bracket_in_its_file_name_is_a_raw_link(
    make_wiki: MakeWiki,
) -> None:
    assert links_in(make_wiki, "# Colour\n\nSee [a](../raw/a(1.md) here.\n") == ["../raw/a(1.md"]


def test_a_raw_field_path_in_angle_brackets_may_start_from_the_wiki_root(
    make_wiki: MakeWiki,
) -> None:
    wiki = make_wiki({"wiki/colour.md": "# Colour\n\n> Raw: </notes/a.md>\n"})

    [article] = load_wiki(wiki).articles

    [link] = article.raw_links
    assert (link.resolved, link.in_raw) == ((wiki / "notes/a.md").resolve(), False)


def test_angle_brackets_in_frontmatter_are_not_links(make_wiki: MakeWiki) -> None:
    wiki = make_wiki(
        {
            "wiki/index.md": "---\nfirst: <colour.md>\n---\n# Index\n",
            "wiki/colour.md": "---\nsource: <../raw/a.md>\n---\n# Colour\n",
            "raw/a.md": RAW,
        }
    )

    found = load_wiki(wiki)

    assert found.articles[0].raw_links == ()
    assert found.index is not None
    assert found.index.entries == ()
