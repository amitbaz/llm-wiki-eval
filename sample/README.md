# Sample Wiki: SurveyJS V1 vs V2

The public sample Wiki anyone, and CI, can run `llm-wiki-eval` on.

## Raw Sources

`raw/surveyjs/` holds eight docs from
[`surveyjs/survey-library`](https://github.com/surveyjs/survey-library) `docs/`: the same four
topics on the `V1` and `V2` branches, so the two versions genuinely disagree on some points.

| Topic | Doc |
| --- | --- |
| Getting started | `get-started-react.md` |
| Conditional logic | `design-survey-conditional-logic.md` |
| Results | `how-to-store-survey-results.md`, `access-and-modify-survey-results.md` |

They are fetched by [`scripts/fetch_sample.py`](../scripts/fetch_sample.py), which pins each
branch to a commit, so a re-run writes the same Raw Sources:

```sh
uv run python scripts/fetch_sample.py
```

Each file is in the `karpathy-llm-wiki` raw format. Its metadata header records the source URL,
the Collected date, the Published date (the last commit that changed the doc), the branch and
commit, and the MIT licence attribution.

## Articles

`wiki/surveyjs/` holds six Articles compiled from the Raw Sources with the
[`karpathy-llm-wiki`](https://github.com/Astro-Han/karpathy-llm-wiki) skill, ingesting the Raw
Sources one at a time in order of Published date, so each V2 doc was compiled into the Article its
V1 doc had created. Where the versions disagree, the Article carries a `Status: Disputed` block.

- Compiled by: Claude Opus 5.5 (`claude-opus-5-5`) in Claude Code
- Compiled on: 2026-12-11

The compiled sample is frozen: Planted Faults are always applied to a copy, never to these files.
`wiki/index.md` and `wiki/log.md` are the skill's index and ingest log. `check` reports no
findings on it.

## Labeled Claims

`labels.json` holds 21 Claims from these Articles, each with a Verdict and quotes proposed by Claude
Opus 5.5 and verified by a human. One is Contradicted, a real mistake in the compiled Wiki:
`accessing-survey-results.md` calls the array from `getPlainData()` flat, but it can be nested.

## Licence

The SurveyJS docs are MIT licensed, Copyright (c) 2015-2025 Devsoft Baltic OÜ (the `V1` branch
states 2015-2023). The full licence is in [LICENSE-surveyjs](LICENSE-surveyjs).
