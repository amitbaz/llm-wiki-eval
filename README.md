# llm-wiki-eval

Read-only evaluator that measures whether an LLM-compiled wiki
([karpathy-llm-wiki](https://github.com/Astro-Han/karpathy-llm-wiki) layout) faithfully reflects
its raw sources. Terms are defined in [GLOSSARY.md](GLOSSARY.md).

## Check a wiki

```sh
uv run llm-wiki-eval check path/to/wiki-project
```

Reports Structural Defects (missing Raw field, broken Raw Link) in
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
