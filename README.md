# llm-wiki-eval

Read-only evaluator that measures whether an LLM-compiled wiki, built on
[Karpathy's LLM Wiki idea](https://gist.github.com/karpathy/442a6bf555914893e9891c11519de94f),
faithfully reflects its raw sources. Terms are defined in [GLOSSARY.md](GLOSSARY.md).

## Check a wiki

```sh
uv run llm-wiki-eval check path/to/wiki-project
```

The project holds a raw folder of Raw Sources (`.md` files) and a wiki folder of Articles, named
`raw/` and `wiki/` by default. Use `--raw-dir` and `--wiki-dir` for other names. No page format is
required: any link from an Article to a file in the raw folder is a Raw Link, whether it sits in
the body, the frontmatter, a metadata header such as a `Raw:` line, or a `[[wikilink]]`. A
wikilink is matched by file name inside the raw folder. See
[ADR 0004](docs/adr/0004-any-link-into-raw-is-a-raw-link.md).

Reports Structural Defects (Article with no Raw Link, broken Raw Link) in
`./llm-wiki-eval-report/report.md` and `findings.json`. Use `--output` to write elsewhere. The wiki
is never written to, so run it from outside the wiki folder or pass `--output`.

## Develop

```sh
uv sync
uv run ruff check && uv run ruff format --check
uv run pyright
uv run lint-imports
uv run pytest
```
