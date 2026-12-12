# Recorded results

How well the evaluator finds mistakes, and how far to trust it. All runs are from 2026-12-12, with Claude
Haiku (`claude-haiku-5-5`).

- **[The starting point](#the-starting-point-of-the-benchmark)** is the newest, and the one to compare
  changes with. On the sample, the evaluator caught 84% and 86% of about 160 Planted Faults in two runs.
  On the Held-out Wiki it caught 88%. It flagged 10% to 12% of the Claims in the unmodified Wikis.
- **[The judge on RAGTruth](#the-judge-on-ragtruth)** tests only the judge, on real mistakes made by
  LLMs. It caught 85 of 100 unsupported sentences and passed 84 of 100 supported ones.
- **[Older runs on 6 Articles](#older-runs-on-6-articles)** are kept for the checked Findings and the
  comparison with Ragas. Don't compare their numbers with the others.

## The starting point of the Benchmark

Three runs of the evaluator at commit `ed9dcab`, before any change meant to improve it: two on the
[sample](../../sample/README.md), one on the [Held-out Wiki](../../held-out/README.md). The two sample runs
are identical, to show how much results vary when nothing has changed.

Later versions are compared with these runs, so use the same **seed 0** and **50 faults per type**:

```sh
uv run llm-wiki-eval bench sample --seed 0 --faults-per-type 50 --concurrency 16 --labels sample/labels.json --contradictions sample/contradictions.json --output after
uv run llm-wiki-eval compare docs/results/baseline/sample-1/bench.json after/bench.json
```

| | Sample, run 1 | Sample, run 2 | Held-out Wiki |
| --- | --- | --- | --- |
| **Faults caught** | 133 of 159 (84%) | 136 of 159 (86%) | 141 of 161 (88%) |
| Swapped literal | 44 of 50 | 45 of 50 | 46 of 50 |
| Invented claim | 42 of 50 | 46 of 50 | 43 of 50 |
| Negated claim | 40 of 50 | 38 of 50 | 42 of 50 |
| Blended contradiction | 7 of 9 | 7 of 9 | 10 of 11 |
| **Claims flagged in the unmodified copy** | 106 of 880 (12%) | 89 of 861 (10%) | 122 of 1016 (12%) |
| Labels: Unsupported Claims caught | 1 of 1 | 1 of 1 | 3 of 3 |
| Labels: Supported Claims passed | 19 of 20 | 19 of 20 | 16 of 17 |
| Cost, with the labels | $1.42 | $1.34 | $2.09 |
| Duration of the benchmark | 10 min 13 s | 9 min 27 s | 13 min 57 s |

The Held-out Wiki did about as well as the sample. The two have different faults and Articles, so a few
points between them mean little. 4 unsupported labels in total are too few to judge the judge by.

### Normal variation

`compare` on the two sample runs ([full output](baseline/sample-1-vs-sample-2.txt)):

- Recall rose by 3 faults, 2 points (p = 0.75). That is not larger than chance, as expected.
- Under that small net change, **25 of the 159 faults changed**: 14 were newly caught and 11 newly missed.
  122 were caught both times and 12 missed both times. So a fault gained or lost is not by itself the
  effect of a change.
- The net changes per Article suggest that two runs of the same version can differ by up to about 12
  faults, 8 points. This is a rough estimate from one pair: 1.96 times the square root of the sum of the
  squared net changes.
- Flagged Claims fell from 106 to 89, also with nothing changed. Most of that is Blended Contradictions,
  from 29 to 17. Extraction took a different number of Claims from most Articles.

### Where misses were lost

| Lost because | Sample, run 1 | Sample, run 2 | Held-out Wiki |
| --- | --- | --- | --- |
| No Claim was taken from the sentence | 18 | 12 | 13 |
| The planted detail was left out of the Claim | 4 | 7 | 3 |
| The judge accepted the Claim | 2 | 2 | 4 |
| A broken LLM answer left it unjudged | 0 | 0 | 0 |
| Unclear | 2 | 2 | 0 |
| **All misses** | **26** | **23** | **20** |

**Most misses happen in extraction, before the judge sees anything**: 22 of 26, 19 of 23 and 16 of 20.
That supports working on extraction first
([ADR 0006](../adr/0006-extraction-accounts-for-every-sentence.md)).

### How alike faults in one Article are

This is the intra-cluster correlation of caught and missed: 0 if an Article says nothing about its faults,
1 if all faults in an Article share one fate. The research assumed 0.2.

| Run | Correlation | 95% interval |
| --- | --- | --- |
| Sample, run 1 | 0.15 | -0.02 to 0.33 |
| Sample, run 2 | -0.04 | -0.12 to 0.03 |
| Held-out Wiki | 0.31 | 0.13 to 0.47 |

The average is 0.14, so 0.2 is not far off. But each run gives a very uncertain value.
[The research](../research/evaluating-the-evaluator.md#checked-against-the-first-real-results) says what
this means for the number of Articles. The correlation is the one-way ANOVA estimate, and the intervals
resample whole Articles. Adjusting for the type of fault changes it by at most 0.01.

### Claims flagged in the unmodified sample

**Nobody has checked these.** `bench` takes all of them for false alarms, but some may be real mistakes in
the Wiki. The counts show where to look first. In each cell, run 1 comes before run 2.

| Topic | Unsupported Claim | Blended Contradiction | Misattributed Claim | Flagged in run 1 | Flagged in run 2 |
| --- | --- | --- | --- | --- | --- |
| earthquakes | 5, 6 | 3, 3 | 0, 0 | 8 of 170 | 9 of 172 |
| mars-analog | 40, 34 | 3, 3 | 2, 2 | 45 of 155 | 39 of 150 |
| monetary-policy | 16, 16 | 19, 8 | 0, 0 | 35 of 181 | 24 of 175 |
| python-packaging | 8, 11 | 4, 2 | 0, 0 | 12 of 149 | 13 of 147 |
| surveyjs | 6, 3 | 0, 1 | 0, 0 | 6 of 225 | 4 of 217 |

- **Flagged Claims are concentrated.** The 6 `mars-analog` Articles and `federal-funds-rate-decisions`
  hold 61 of the 106 in run 1 and 49 of the 89 in run 2.
- Most Unsupported Claims were judged Not Found, not Contradicted: 64 of 75, and 56 of 70.

<details>
<summary>Per Article</summary>

| Article | Unsupported Claim | Blended Contradiction | Misattributed Claim | Flagged in run 1 | Flagged in run 2 |
| --- | --- | --- | --- | --- | --- |
| [monetary-policy/federal-funds-rate-decisions](../../sample/wiki/monetary-policy/federal-funds-rate-decisions.md) | 4, 4 | 12, 6 | 0, 0 | 16 of 28 | 10 of 19 |
| [mars-analog/mars-dune-alpha-habitat](../../sample/wiki/mars-analog/mars-dune-alpha-habitat.md) | 10, 10 | 0, 0 | 1, 1 | 11 of 22 | 11 of 22 |
| [mars-analog/life-in-the-habitat](../../sample/wiki/mars-analog/life-in-the-habitat.md) | 10, 8 | 0, 1 | 0, 0 | 10 of 34 | 9 of 36 |
| [mars-analog/selecting-an-analog-crew](../../sample/wiki/mars-analog/selecting-an-analog-crew.md) | 12, 6 | 0, 0 | 0, 0 | 12 of 29 | 6 of 17 |
| [mars-analog/chapea-mission-2](../../sample/wiki/mars-analog/chapea-mission-2.md) | 3, 5 | 2, 1 | 0, 0 | 5 of 28 | 6 of 31 |
| [mars-analog/communication-delay](../../sample/wiki/mars-analog/communication-delay.md) | 4, 3 | 1, 1 | 0, 0 | 5 of 23 | 4 of 22 |
| [monetary-policy/inflation-in-2024](../../sample/wiki/monetary-policy/inflation-in-2024.md) | 1, 4 | 2, 1 | 0, 0 | 3 of 30 | 5 of 30 |
| [monetary-policy/labor-market-in-2024](../../sample/wiki/monetary-policy/labor-market-in-2024.md) | 4, 1 | 1, 1 | 0, 0 | 5 of 21 | 2 of 25 |
| [monetary-policy/september-2024-rate-cut](../../sample/wiki/monetary-policy/september-2024-rate-cut.md) | 3, 3 | 1, 0 | 0, 0 | 4 of 28 | 3 of 34 |
| [python-packaging/declaring-dependencies](../../sample/wiki/python-packaging/declaring-dependencies.md) | 2, 2 | 2, 1 | 0, 0 | 4 of 29 | 3 of 28 |
| [monetary-policy/longer-run-goals-and-strategy](../../sample/wiki/monetary-policy/longer-run-goals-and-strategy.md) | 2, 1 | 3, 0 | 0, 0 | 5 of 25 | 1 of 17 |
| [python-packaging/package-index-api](../../sample/wiki/python-packaging/package-index-api.md) | 1, 4 | 1, 0 | 0, 0 | 2 of 35 | 4 of 35 |
| [python-packaging/project-metadata](../../sample/wiki/python-packaging/project-metadata.md) | 3, 3 | 0, 0 | 0, 0 | 3 of 25 | 3 of 11 |
| [earthquakes/earthquake-triggers-and-myths](../../sample/wiki/earthquakes/earthquake-triggers-and-myths.md) | 3, 2 | 0, 0 | 0, 0 | 3 of 18 | 2 of 23 |
| [earthquakes/induced-earthquakes](../../sample/wiki/earthquakes/induced-earthquakes.md) | 0, 1 | 2, 2 | 0, 0 | 2 of 24 | 3 of 26 |
| [mars-analog/chapea-program](../../sample/wiki/mars-analog/chapea-program.md) | 1, 2 | 0, 0 | 1, 1 | 2 of 19 | 3 of 22 |
| [python-packaging/license-metadata](../../sample/wiki/python-packaging/license-metadata.md) | 1, 2 | 1, 1 | 0, 0 | 2 of 20 | 3 of 26 |
| [monetary-policy/december-2024-rate-cut](../../sample/wiki/monetary-policy/december-2024-rate-cut.md) | 2, 2 | 0, 0 | 0, 0 | 2 of 30 | 2 of 30 |
| [surveyjs/dynamic-texts](../../sample/wiki/surveyjs/dynamic-texts.md) | 3, 1 | 0, 0 | 0, 0 | 3 of 55 | 1 of 34 |
| [earthquakes/earthquake-prediction-and-forecasting](../../sample/wiki/earthquakes/earthquake-prediction-and-forecasting.md) | 0, 1 | 1, 1 | 0, 0 | 1 of 15 | 2 of 17 |
| [earthquakes/earthquake-early-warning](../../sample/wiki/earthquakes/earthquake-early-warning.md) | 1, 1 | 0, 0 | 0, 0 | 1 of 18 | 1 of 17 |
| [earthquakes/what-causes-earthquakes](../../sample/wiki/earthquakes/what-causes-earthquakes.md) | 1, 1 | 0, 0 | 0, 0 | 1 of 27 | 1 of 23 |
| [surveyjs/accessing-survey-results](../../sample/wiki/surveyjs/accessing-survey-results.md) | 1, 1 | 0, 0 | 0, 0 | 1 of 31 | 1 of 28 |
| [surveyjs/storing-survey-results](../../sample/wiki/surveyjs/storing-survey-results.md) | 1, 1 | 0, 0 | 0, 0 | 1 of 28 | 1 of 29 |
| [monetary-policy/neutral-rate](../../sample/wiki/monetary-policy/neutral-rate.md) | 0, 1 | 0, 0 | 0, 0 | 0 of 19 | 1 of 20 |
| [python-packaging/build-system-requirements](../../sample/wiki/python-packaging/build-system-requirements.md) | 1, 0 | 0, 0 | 0, 0 | 1 of 12 | 0 of 29 |
| [surveyjs/expressions](../../sample/wiki/surveyjs/expressions.md) | 1, 0 | 0, 0 | 0, 0 | 1 of 57 | 0 of 67 |
| [surveyjs/react-getting-started](../../sample/wiki/surveyjs/react-getting-started.md) | 0, 0 | 0, 1 | 0, 0 | 0 of 24 | 1 of 24 |

The other 5 Articles had none in either run.

</details>

The literal check also reported 9 literals in each run, which are not Claims: 6 in
`federal-funds-rate-decisions`, 2 in `what-causes-earthquakes` and 1 in `inflation-in-2024`.

### The files

In [baseline/](baseline):

- `bench.json` for each run: the scores, every Planted Fault and its outcome, and the comparison with the
  labels. `compare` needs nothing else.
- `judge-results.md` for the sample runs: the same comparison with the labels, to read.
- `clean-findings.json.xz` and `corrupted-findings.json.xz` for the sample runs: every Claim, Verdict and
  reason. Unpack one with `xz -dk`.

Left out: `answer-key.json`, whose faults are all in `bench.json`, and `report.md`, which shows what is in
`findings.json`. For the Held-out Wiki, the Findings and `judge-results.md` are also left out, because
[nobody may tune on its individual misses](../../CONTRIBUTING.md#use-the-held-out-wiki). Its `bench.json`
does list them, since `compare` needs them, so read only the totals.

## The judge on RAGTruth

`labels judge` gave the judge 200 sentences that LLMs wrote from news articles and web pages, in which
people had marked the mistakes. [The selection](../../ragtruth/README.md) explains where they come from.
The files are in [judge-ragtruth/](judge-ragtruth).

```sh
uv run llm-wiki-eval labels judge --ragtruth ragtruth/selection.json --yes --output docs/results/judge-ragtruth
```

It ran on 2026-12-12 with Claude Haiku (`claude-haiku-5-5`), in 200 calls, for $0.06.

| Against RAGTruth's labels | Result | 95% interval |
| --- | --- | --- |
| Unsupported Claims caught | 85 of 100 (85%) | 77% to 91% |
| Supported Claims passed | 84 of 100 (84%) | 76% to 90% |

This is the main result. The intervals here are Wilson intervals. Of the 85 caught, 21 were caught as the wrong kind: 15 Contradicted Claims
judged Not Found, and 6 the other way round.

### After an LLM's review

An LLM then read all 52 disagreements against the source texts.
[Its notes](judge-ragtruth/review.md) say who was wrong in each:

| Who was wrong | Disagreements |
| --- | --- |
| RAGTruth's label | 27 |
| The judge | 13 |
| Debatable | 10 |
| Our rewording of the sentence | 2 |

With those 27 labels corrected, the 2 reworded sentences left out, and the debatable ones still counted
under RAGTruth's label:

| After an LLM's review, not checked by a human | Result | 95% interval |
| --- | --- | --- |
| Unsupported Claims caught | 94 of 106 (89%) | 81% to 93% |
| Supported Claims passed | 87 of 92 (95%) | 88% to 98% |

**Don't quote these as the judge's score.** Only disagreements were reviewed. Where the judge and a wrong
label agree, nobody looked, so the corrected scores lean in the judge's favour. The reviewer is also a
Claude model, like the judge. The intervals cover chance in choosing the sentences, not these two
problems.

**The judge's 9 wrong passes have two patterns.** In 4, one detail is wrong, such as who sued whom. In
the other 5, something likely was added that the text doesn't say.

### What it means for Wiki labels

**More labels from Wikis are needed, but a small, aimed set.** RAGTruth shows that the judge catches most
real mistakes in news and web text. It can't show that for a Wiki: it has no versions, code, Raw Links or
Comparative Claims. The sample has 21 Labeled Claims, and only 1 is Contradicted.

1. Label 30 unsupported Claims from Wikis first, about half Contradicted and half Not Found. Aim them at
   the two patterns above. Grow to 50 if the result is unclear.
2. Use real mistakes where there are any. Report reviewed Planted Faults separately.
3. Have a human label some without seeing an agent's proposal. Half of these disagreements came down to
   the label, so labels need as much care as the judge.
4. Don't add more RAGTruth sentences. They would narrow the intervals, but not answer the Wiki question.

30 is enough to spot a serious weakness, not a small change: 27 of 30 caught would still mean anything
from 74% to 97%. The reasoning is in
[Evaluating the evaluator](../research/evaluating-the-evaluator.md#6-labels).

### What was left out of the files

The source texts and the annotators' notes are not ours to publish. Two of the judge's reasons, 35 and 36,
quoted 15 words or more in a row from a source, so they were shortened, marked `[…]`. Nothing else was
changed. The sentences themselves are as RAGTruth's LLMs wrote them, and a few closely follow their
source.

## Older runs on 6 Articles

> These runs used the sample when it had only its 6 SurveyJS Articles, which have not changed. It now has
> 33 on five topics, so the commands below cost more and give other numbers. `compare` can't read this
> `bench.json`, which has the older `schema_version` 1.

- **`eval`** found the one known mistake in those Articles, for $0.21. It also raised 2 false alarms.
- **`bench`** planted 39 faults. With the default settings, the evaluator caught 21 of the 30 changed or
  invented statements, and none of the 9 removed `Status: Disputed` blocks.

Each is one run on one small Wiki, and an LLM judges the Claims, so another run can differ.

### The eval run

The evaluator's own output is in [report.md](sample-report/report.md) and
[findings.json](sample-report/findings.json).

```sh
uv run llm-wiki-eval eval sample --yes --output docs/results/sample-report
```

It used the default settings, which judge each Claim against the best-matching passages.

| | Estimated | Actual |
| --- | --- | --- |
| Articles | 6 | 6 |
| Claims | about 303 | 214 |
| LLM calls | about 612 | 414 |
| Cost | about $0.10 | $0.21 |
| Duration | about 19 minutes | 10 minutes 46 seconds |

It cost twice the estimate, which
[leaves out some of the work](../how-it-works.md#why-the-estimate-is-rough). The estimate has since
been changed to allow for Comparative Claims and to count tokens better. It now says about $0.15,
because prompts have also been [cached](../how-it-works.md#what-is-cached) since this run; without the
cache it would say $0.24.

#### Score per Article

The Faithfulness Score is the share of an Article's Claims that its linked Raw Sources support.

| Article | Faithfulness Score | Claims | Findings |
| --- | --- | --- | --- |
| [Accessing survey results](../../sample/wiki/surveyjs/accessing-survey-results.md) | 96% | 28 | 1 |
| [Storing survey results](../../sample/wiki/surveyjs/storing-survey-results.md) | 97% | 32 | 1 |
| [Conditional visibility and triggers](../../sample/wiki/surveyjs/conditional-visibility-and-triggers.md) | 100% | 33 | 0 |
| [Dynamic texts](../../sample/wiki/surveyjs/dynamic-texts.md) | 100% | 37 | 0 |
| [Expressions](../../sample/wiki/surveyjs/expressions.md) | 100% | 57 | 0 |
| [React getting started](../../sample/wiki/surveyjs/react-getting-started.md) | 100% | 27 | 1 |

A Blended Contradiction doesn't lower the score, because one Raw Source does support the Claim. That is
why React getting started has a Finding and 100%.

#### The real mistake

> Full survey results are available as a flat array through getPlainData().

The Article calls the array flat. Both Raw Sources show that an entry can hold a nested `data` array,
so the array isn't flat. The evaluator reported an Unsupported Claim, with the Verdict Contradicted.

This is also the only Contradicted Claim among the 21 human-verified ones in
[`sample/labels.json`](../../sample/labels.json). `check` can't find it, because no number, date or
quote is wrong.

#### The false alarms

**"Only" is not in the text.** "The V2 docs give only your own database as a storage option" is true:
the V2 docs name no other option. The judge answered Not Found, because they never say that it is the
only one. It was reported as an Unsupported Claim.

**The Claim is about one version.** "The V1 guide lists a SurveyJS + React Quickstart Template" is true
of V1. It was also judged against the V2 guide, which has no such template, so it was reported as a
Blended Contradiction.

None of the 31 Comparative Claims, such as "The V1 and V2 docs describe the same API", was reported.
They are [judged against both Raw Sources together](../how-it-works.md#claims-that-compare-sources).

#### How the Findings were checked

The labels in `sample/labels.json`, all verified by a human, cover all three Findings: the real mistake
in the same words, and the two false alarms in slightly different ones.

### The benchmark run

`bench` plants known faults in a copy of the wiki and counts how many are caught. This run compares
two retrieval modes, and compares the evaluator with Ragas Faithfulness, using the same model.
[How it works](../how-it-works.md#how-the-benchmark-is-scored) explains the faults and the scores. The
files are in [bench-6-articles/](bench-6-articles).

```sh
uv run --extra baselines llm-wiki-eval bench sample --retrieval both --labels sample/labels.json --yes --output docs/results/bench-6-articles
```

#### Against the best-matching passages

This is the default mode, `hybrid`.

| Planted Fault | Evaluator caught | Evaluator precision | Ragas caught | Ragas precision |
| --- | --- | --- | --- | --- |
| Swapped literal | 6 of 10 | 67% | 9 of 10 | 17% |
| Invented claim | 10 of 10 | 71% | 10 of 10 | 18% |
| Negated claim | 5 of 10 | 56% | 9 of 10 | 17% |
| Removed Disputed block | 0 of 9 | n/a | not scored | not scored |

#### Against whole Raw Sources

This is `full-context` mode.

| Planted Fault | Evaluator caught | Evaluator precision | Ragas caught | Ragas precision |
| --- | --- | --- | --- | --- |
| Swapped literal | 7 of 10 | 75% | 9 of 10 | 21% |
| Invented claim | 10 of 10 | 77% | 10 of 10 | 23% |
| Negated claim | 8 of 10 | 73% | 10 of 10 | 23% |
| Removed Disputed block | 0 of 9 | n/a | not scored | not scored |

#### What the numbers say

**Ragas catches more, and the evaluator raises fewer false alarms.** Ragas caught 28 of the 30 faults
it can report in `hybrid` mode, and the evaluator caught 21. But 45 sentences Ragas flagged on the
copy with faults were false alarms, against 4 Findings from the evaluator. One of those 4 is
the real mistake above.

**The default mode costs a third as much, and caught fewer faults.** The evaluator caught 21 faults in
`hybrid` mode and 25 in `full-context` mode. Most of the gap is in negated claims. With 10 faults of
each type and one run, part of it may be chance.

| Mode | Evaluator cost | Ragas cost |
| --- | --- | --- |
| `hybrid` | $0.41 | $0.25 |
| `full-context` | $1.35 | $1.19 |

**No removed Disputed block was caught.** Don't rely on the evaluator to notice that an Article hides
a disagreement between its sources. One likely reason is that many of the statements left behind are
still true, such as "The V1 docs register a custom function with
`FunctionFactory.Instance.register`", so no Raw Source contradicts them. That has not been proven.
`bench` no longer plants this fault: it left mostly true statements behind
([ADR 0010](../adr/0010-planted-contradictions-from-a-verified-file.md)).

**Most missed swapped literals are in inline code**, such as `age({birthdate}) >= 57`: 3 of the 4 in
`hybrid` mode, and all 3 in `full-context` mode. The literal check skips code, so only the LLM could
have caught them.

#### False alarms on the unmodified copy

| Mode | Evaluator | Ragas |
| --- | --- | --- |
| `hybrid` | 5 of 210 Claims (2%) | 41 of 150 sentences (27%) |
| `full-context` | 5 of 223 Claims (2%) | 27 of 150 sentences (18%) |

The evaluator counts Claims and Ragas counts sentences, so don't compare these percentages directly.
Everything flagged here is taken for a false alarm, so the 5 include the real mistake above, which the
evaluator reported in both modes.

To run it on your own wiki, see [Benchmark the evaluator](../how-to/benchmark.md).
