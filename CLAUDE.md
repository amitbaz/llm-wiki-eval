## Codemap

`src/llm_wiki_eval/`, highest layer first. Each layer imports only from layers below it.

- `cli/`: commands, options, real LLM and embedding providers
- `bench/`: plants known faults in a copy of a Wiki and scores the evaluator against them, beside an optional Ragas baseline; also tests the judge alone and compares two Benchmarks
- `report/`: writes the JSON and Markdown files of `check`, `eval`, `bench` and `labels judge`
- `checks/`: structural, literal and faithfulness checks; run flow, worker threads, checkpoints, cost estimate
- `judge/`: judges a Claim against Raw Source passages; the only module that imports DeepEval
- `retrieval/`: finds relevant Raw Source passages; keyword and vector search, caches
- `wiki/`: read-only parser for Articles, Raw Links and the index
- `core/`: shared models and provider interfaces

`judge/` and `retrieval/` share a layer and don't import each other.

## Changes and releases

- Before opening a PR, follow "Open a pull request" in `CONTRIBUTING.md`, including its changelog line. If users won't notice the change, add the `skip-changelog` label to the PR and say so in its description.
- Before a paid `bench` run, follow "Measure a change with a paid run" in `CONTRIBUTING.md`.
- To release, follow "Release a version" in `CONTRIBUTING.md`. Draft the changelog section from the commits since the last tag, or all commits if there is no tag. If the `release-skills` skill is available, use it only for that draft and the version proposal; `CONTRIBUTING.md` overrides its other steps. Ask before pushing a tag or publishing a release.

## Agent skills

Make every change to a skill in `.agents/skills/` through the `skill-creator` skill, including its test runs and the maintainer's review. A subagent reports the change it needs to its orchestrator instead.

### Issue tracker

Issues live in GitHub Issues for `amitbaz/llm-wiki-eval`, managed with the `gh` CLI. See `docs/agents/issue-tracker.md`.

### Triage labels

Default vocabulary: `needs-triage`, `needs-info`, `ready-for-agent`, `ready-for-human`, `wontfix`. See `docs/agents/triage-labels.md`.

### Domain docs

Single-context: one `GLOSSARY.md` and `docs/adr/` at the repo root. See `docs/agents/domain.md`.

### Design

Before any design work, read `design/README.md` and follow it. It holds the design rules, the tokens and components, and how to use and change the files in `design/`.
