# Follow a link through a source page to its Raw Source

Many Karpathy-style Wikis don't link Articles to Raw Sources. They give each Raw Source a source page in `wiki/sources/` that summarises it, and their other pages cite source pages. better-second-brain names the Raw Source on the source page as plain text (`` `bench/raw/widgets.md` ``); llm-wiki-agent names it in frontmatter (`source_file: raw/widgets.md`) and lists source page slugs under `sources:`. Under ADR 0004 alone, `check` reports every page of such a Wiki as having no Raw Link, and `eval` judges nothing.

A page is a source page when it is in the `sources` folder of the wiki folder and its text names exactly one Raw Source by its path from the Wiki root, such as `raw/widgets.md`, maybe after other folders. That name is the source page's Raw Link. A link from any page to a source page is a Raw Link to the source page's Raw Source: a path link, a `[[wikilink]]` that matches that page and no other, or an item of a `sources:` list in frontmatter, read as a wikilink name.

Source pages stay Articles and are judged against their one Raw Source. A source page is where a Wiki first restates its Raw Source, so its errors are the ones the rest of the Wiki copies, and judging it against a single Raw Source is the cheapest and most reliable judging there is.

## Considered Options

- **Any page that names one Raw Source is a source page:** works without a `sources` folder, but an ordinary Article that mentions one path in passing would pass its Raw Source on to every page that links to it.
- **Name the Raw Source by file name alone:** catches more, but a word such as `widgets.md` in a sentence would make a page a source page.
- **Follow links through any page, any number of steps:** every Article would end up linked to most of the Wiki.
- **Don't judge source pages:** cheaper, but leaves unchecked the pages whose mistakes spread.

## Consequences

- A Wiki that keeps its source pages in another folder, or names Raw Sources only by title, still gets "no Raw Link" findings.
- A source page that names two or more Raw Sources is an ordinary Article; links to it are not followed.
- A wikilink that matches a source page and another page of the same name is not followed.
- The Claims of a concept page are judged against the Raw Sources of the source pages it cites, not against the source pages, so a claim copied from a wrong source page is still caught.
