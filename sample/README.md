# Sample Wiki

This is the public sample Wiki, which anyone can run `llm-wiki-eval` on, and which continuous integration
(CI) checks. It has 33 Articles compiled from 58 Raw Sources, on five topics:

| Topic | Articles | Raw Sources | Kind of source |
| --- | --- | --- | --- |
| `surveyjs` | 6 | 8 | software docs, versions V1 and V2 |
| `earthquakes` | 8 | 24 | short answers to common questions, from the U.S. Geological Survey (USGS) |
| `monetary-policy` | 7 | 8 | statements and press conference transcripts from the Federal Reserve |
| `mars-analog` | 6 | 9 | NASA web pages and podcast transcripts about its simulated Mars missions |
| `python-packaging` | 6 | 9 | Python Enhancement Proposals (PEPs) |

17 Articles link to more than two Raw Sources.

We tune the evaluator on this Wiki. The [Held-out Wiki](../held-out/README.md), about different topics,
checks that improvements hold elsewhere: see
[ADR 0009](../docs/adr/0009-tune-on-the-sample-check-on-a-held-out-wiki.md).

## Raw Sources

Each file is in the `karpathy-llm-wiki` raw format. Its metadata header records the source URL, the
Collected date, the Published date and the licence. Text was converted to Markdown without changing the
wording; menus, page headers and similar clutter were removed.

### SurveyJS

`raw/surveyjs/` holds eight docs from
[`surveyjs/survey-library`](https://github.com/surveyjs/survey-library) `docs/`: the same four docs, on
three topics, from the `V1` and `V2` branches. So the two versions disagree on some points.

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

The header also records the branch and commit, and the Published date is that of the last commit that
changed the doc.

### The other topics

These are copies collected on 2026-12-12, and no script fetches them again. Most are web pages, which
can change at any time. The PEPs come from one commit of
[`python/peps`](https://github.com/python/peps), which their source URLs name.

## Articles

The Articles were compiled with the
[`karpathy-llm-wiki`](https://github.com/Astro-Han/karpathy-llm-wiki) skill. Where sources disagree, an
Article carries a `Status: Disputed` block.

- Compiled by: Claude Opus 5.5 (`claude-opus-5-5`) in Claude Code
- Compiled on: 2026-12-11 (`surveyjs`) and 2026-12-12 (the other topics)

For `surveyjs`, the Raw Sources were ingested one at a time in order of Published date, so each V2 doc
was compiled into the Article its V1 doc had created. For the other topics, all Raw Sources of a topic
were read first, and then its Articles were written.

Nobody has corrected the Articles, so they hold whatever mistakes the LLM made. The compiled sample is
frozen: Planted Faults are always applied to a copy, never to these files. `wiki/index.md` and
`wiki/log.md` are the skill's index and ingest log.

## What `check` reports

`check` reports nine Findings, all `literal not in Raw Sources`:

| Article | Literal | Cause |
| --- | --- | --- |
| `what-causes-earthquakes.md` | `2004 M`, `2011 M` | False alarm. `check` reads "2004 M9.1", a year and a magnitude, as one number. |
| `federal-funds-rate-decisions.md` | `2024-09-18`, `2024-11-07`, `2024-12-18`, `2025-12-10` | The sources spell out the month. The dates are right. |
| `federal-funds-rate-decisions.md` | "in considering additional adjustments", "in considering the extent and timing of additional adjustments" | The sources have a capital "In". |
| `inflation-in-2024.md` | `2022` | The source says "'22". |

## Labeled Claims

`labels.json` holds 21 Claims from the SurveyJS Articles, each with a Verdict and quotes proposed by
Claude Opus 5.5 and verified by a human. One is Contradicted, a real mistake in the compiled Wiki:
`accessing-survey-results.md` calls the array from `getPlainData()` flat, but it can be nested.

## Contradictions

`contradictions.json` holds 9 statements that one linked Raw Source supports and another contradicts,
for `bench --contradictions` to plant: 4 in the SurveyJS Articles, 2 each in `mars-analog` and
`python-packaging`, and 1 in `earthquakes`. Claude Opus 5.5 proposed them, and a human verified each
one. An independent LLM review, by Claude Sonnet 5.5, served as a second opinion. Only the human's
decision counts.

## Licences

Every Raw Source may be shared here. Each licence was read at its source on 2026-12-12, except the
SurveyJS one, which `fetch_sample.py` reads from the repository.

| Topic | Licence | Stated at |
| --- | --- | --- |
| `surveyjs` | MIT, Copyright (c) 2015-2025 Devsoft Baltic OÜ (the `V1` branch states 2015-2023) | [LICENSE-surveyjs](LICENSE-surveyjs) |
| `earthquakes` | U.S. public domain. Credit: U.S. Geological Survey | [USGS copyrights and credits](https://www.usgs.gov/information-policies-and-instructions/copyrights-and-credits) |
| `monetary-policy` | Public domain. Source: Board of Governors of the Federal Reserve System | [Federal Reserve disclaimer](https://www.federalreserve.gov/disclaimer.htm) |
| `mars-analog` | Not subject to copyright in the United States. Source: NASA | [NASA images and media guidelines](https://www.nasa.gov/nasa-brand-center/images-and-media/) |
| `python-packaging` | Public domain (PEPs 427, 503 and 518), or public domain or CC0-1.0 (the others) | the Copyright section of each PEP |

Only text was copied, no images or audio. None of these organizations endorses this project. The podcast
transcripts include the words of mission volunteers whom NASA interviewed and published.
