## Codemap

`src/llm_wiki_eval/`, highest layer first. Each layer imports only from layers below it.

- `cli/`: commands, options, real LLM and embedding providers
- `bench/`: plants known faults in a copy of a Wiki and scores the evaluator against them, beside an optional Ragas baseline
- `report/`: writes `findings.json` and `report.md`
- `checks/`: structural, literal and faithfulness checks; run flow, checkpoints, cost estimate
- `judge/`: judges a Claim against a Raw Source passage; the only module that imports DeepEval
- `retrieval/`: finds relevant Raw Source passages; keyword and vector search, caches
- `wiki/`: read-only parser for Articles, Raw Links and the index
- `core/`: shared models and provider interfaces

`judge/` and `retrieval/` share a layer and don't import each other.

## Agent skills

### Issue tracker

Issues live in GitHub Issues for `amitbaz/llm-wiki-eval`, managed with the `gh` CLI. See `docs/agents/issue-tracker.md`.

### Triage labels

Default vocabulary: `needs-triage`, `needs-info`, `ready-for-agent`, `ready-for-human`, `wontfix`. See `docs/agents/triage-labels.md`.

### Domain docs

Single-context: one `GLOSSARY.md` and `docs/adr/` at the repo root. See `docs/agents/domain.md`.
