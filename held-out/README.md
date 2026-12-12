# Held-out Wiki

We benchmark the evaluator on this Wiki but never tune it here, to see whether an improvement holds
beyond the public [sample](../sample/README.md). It is a warning light, not proof: see
[ADR 0009](../docs/adr/0009-tune-on-the-sample-check-on-a-held-out-wiki.md).

**Before you run the evaluator on it, read
[the rules](../CONTRIBUTING.md#use-the-held-out-wiki). Log every use in [USES.md](USES.md).**

It has 36 Articles compiled from 82 Raw Sources, on five topics that the sample does not cover:

| Topic | Articles | Raw Sources | Kind of source |
| --- | --- | --- | --- |
| `ocean` | 9 | 18 | podcast transcripts from NOAA's National Ocean Service |
| `digital-identity` | 7 | 12 | parts of NIST Special Publication 800-63B, revisions 3 and 4 |
| `kubernetes` | 9 | 23 | documentation of versions v1.21 and v1.36, and blog posts |
| `rust-language` | 6 | 12 | Rust RFCs (design proposals) |
| `supreme-court` | 5 | 17 | U.S. Supreme Court opinions, with concurrences and dissents |

23 Articles link to more than two Raw Sources. Many sources really disagree, such as two revisions of
a standard, or a majority and its dissent: the Articles have 42 `Status: Disputed` blocks.

## Raw Sources

Each file is in the `karpathy-llm-wiki` raw format. Its metadata header records the source URL, the
Collected date, the Published date and the licence. All were collected on 2026-12-12, and no script
fetches them again.

Text was converted to Markdown without changing the wording. Menus, page headers, images and similar
clutter were removed, and long publications were split into parts. In the Kubernetes files, template
tags were also replaced by the text they produce, and comments and videos were removed.

The Kubernetes and Rust files come from fixed commits, which their source URLs name.

## Articles

The Articles were compiled with the
[`karpathy-llm-wiki`](https://github.com/Astro-Han/karpathy-llm-wiki) skill.

- Compiled by: Claude Opus 5.5 (`claude-opus-5-5`) in Claude Code
- Compiled on: 2026-12-12

All Raw Sources of a topic were read first, and then its Articles were written. Nobody has corrected
them, so they hold whatever mistakes the LLM made. This Wiki is frozen: Planted Faults are always
applied to a copy, never to these files. `wiki/index.md` and `wiki/log.md` are the skill's index and
ingest log.

## What `check` reports

`check` reports six Findings, all `literal not in Raw Sources`. None is a factual mistake:

| Article | Literal | Cause |
| --- | --- | --- |
| `cleaning-up-finished-jobs.md`, `container-lifecycle-hooks.md`, `cronjobs.md` | `1.36` | The sources write "v1.36". |
| `pod-security.md` | `2021` | The year comes from a source's Published date, not its text. |
| `high-tide-flooding.md` | `2015` | The year comes from a source's Published date, not its text. |
| `async-fn-in-traits.md` | "some type that behaves like this" | The Article's own paraphrase, in quotation marks. |

## Labeled Claims and contradictions

| File | Holds | Used by |
| --- | --- | --- |
| `labels.json` | 21 Labeled Claims from all five topics: 17 Supported, 4 Not Found | `bench --labels`, `labels judge` |
| `contradictions.json` | 11 statements that one linked Raw Source supports and another contradicts: 5 in `digital-identity`, 3 in `kubernetes`, 2 in `supreme-court`, 1 in `rust-language` | `bench --contradictions` |

The 4 Not Found Claims are real mistakes: the Articles say more than their Raw Sources do. They stay as
they are, because this Wiki is frozen.

Claude Opus 5.5 proposed every entry, and a human verified each one. An independent LLM review, by
Claude Sonnet 5.5, served as a second opinion. Only the human's decision counts.

## Licences

Every Raw Source may be shared here. Each licence was read at its source on 2026-12-12.

| Topic | Licence | Stated at |
| --- | --- | --- |
| `ocean` | Public domain. Credit: NOAA's National Ocean Service | [National Ocean Service FAQ](https://oceanservice.noaa.gov/about/faq.html) |
| `digital-identity` | Not subject to copyright in the United States. Source: National Institute of Standards and Technology | both publications, and [NIST's licensing statements](https://www.nist.gov/open/copyright-fair-use-and-licensing-statements-srd-data-software-and-technical-series-publications) |
| `kubernetes` | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), The Kubernetes Authors. Changes are described under [Raw Sources](#raw-sources) | [LICENSE in `kubernetes/website`](https://github.com/kubernetes/website/blob/main/LICENSE) |
| `rust-language` | MIT or Apache-2.0, the RFCs' contributors. Used here under [MIT](LICENSE-rust-rfcs) | [`rust-lang/rfcs`](https://github.com/rust-lang/rfcs#license) |
| `supreme-court` | Public domain, a work of the U.S. Government (17 U.S.C. 105) | [govinfo policies](https://www.govinfo.gov/about/policies) |

The Rust RFC repository says that some older parts are not relicensed yet, so only RFCs from 2018 or
later are used.

Only text was copied, no images, audio or video. None of these organizations endorses this project. The
podcast transcripts include the words of guests whom NOAA interviewed and published.
