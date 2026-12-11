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

`wiki/` is empty until the Raw Sources are compiled into Articles, so `check` reports every Raw
Source as unreferenced for now.

## Licence

The SurveyJS docs are MIT licensed, Copyright (c) 2015-2025 Devsoft Baltic OÜ (the `V1` branch
states 2015-2023). The full licence is in [LICENSE-surveyjs](LICENSE-surveyjs).
