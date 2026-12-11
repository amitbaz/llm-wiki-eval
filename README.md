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

Reports Structural Defects in `./llm-wiki-eval-report/report.md` and `findings.json`:

- an Article with no Raw Link, a broken Raw Link, or a `Raw:` field link outside the raw folder
- a literal (15+ character quote, ISO date, or specific number such as `10,000`, `2.1.80`,
  `42K`, `99.9%` or `2026`) not found verbatim in the body of the Article's linked Raw Sources
- a Raw Source no Article links to, unless `log.md` records its ingest as "no material"
- index drift: an Article missing from `index.md`, an entry with no Article file, or an
  `Updated` date that differs from the Article's. A Wiki with no index, or an index that links
  to no Markdown file in the wiki folder, gets none of these; dates are compared only where both sides record one.
 Use `--output` to write elsewhere. The wiki
is never written to, so run it from outside the wiki folder or pass `--output`.

## Sample Wiki

[`sample/`](sample) is a public Wiki of SurveyJS docs from the `V1` and `V2` branches (MIT). CI
runs `check` on it. See [sample/README.md](sample/README.md).

## Credits

The deterministic checks are a native port of `scripts/check_evidence.py` from
[Astro-Han/karpathy-llm-wiki](https://github.com/Astro-Han/karpathy-llm-wiki) (MIT, Copyright (c)
2026 Yuhan Lei), and index drift follows that skill's lint rules. See
[ADR 0001](docs/adr/0001-reimplement-upstream-evidence-checks.md). A parity test runs the upstream
script, kept in [tests/upstream](tests/upstream), on a shared fixture Wiki.

## Develop

```sh
uv sync
uv run ruff check && uv run ruff format --check
uv run pyright
uv run lint-imports
uv run pytest
```
