# Results on the sample wiki

Two runs on the [sample wiki](../../sample/README.md) show what the evaluator finds and how far to
trust it:

- **`eval`** found the one known mistake in the wiki, for $0.10. It also raised 14 false alarms, most
  of them on sentences that compare two Raw Sources.
- **`bench`** planted 39 faults. The evaluator caught 6 to 8 of every 10 changed or invented
  statements, and none of the 9 removed `Status: Disputed` blocks.

Both ran on 2026-12-11 with Claude Haiku (`claude-haiku-5-5`). Each is one run on one small wiki, and
an LLM judges the Claims, so another run can differ.

## The eval run

The evaluator's own output is in [report.md](sample-report/report.md) and
[findings.json](sample-report/findings.json).

```sh
uv run llm-wiki-eval eval sample --yes --output docs/results/sample-report
```

It used the default settings, which judge each Claim against the best-matching passages.

| | Estimated | Actual |
| --- | --- | --- |
| Articles | 6 | 6 |
| Claims | about 303 | 142 |
| LLM calls | about 612 | 347 |
| Cost | about $0.10 | $0.10 |
| Duration | about 19 minutes | 9 minutes 20 seconds |

### Score per Article

The Faithfulness Score is the share of an Article's Claims that its linked Raw Sources support.

| Article | Faithfulness Score | Claims | Findings |
| --- | --- | --- | --- |
| [React getting started](../../sample/wiki/surveyjs/react-getting-started.md) | 83% | 24 | 5 |
| [Dynamic texts](../../sample/wiki/surveyjs/dynamic-texts.md) | 88% | 16 | 2 |
| [Accessing survey results](../../sample/wiki/surveyjs/accessing-survey-results.md) | 90% | 29 | 4 |
| [Storing survey results](../../sample/wiki/surveyjs/storing-survey-results.md) | 90% | 30 | 3 |
| [Conditional visibility and triggers](../../sample/wiki/surveyjs/conditional-visibility-and-triggers.md) | 95% | 22 | 1 |
| [Expressions](../../sample/wiki/surveyjs/expressions.md) | 100% | 21 | 0 |

False alarms lower these scores, so the Articles are more faithful than the numbers suggest.

### The real mistake

> Full survey results are available as a flat array through getPlainData().

The Article calls the array flat. Both Raw Sources show that an entry can hold a nested `data` array,
so the array isn't flat. The evaluator reported an Unsupported Claim, with the Verdict Contradicted.

This is also the only Contradicted Claim among the 21 human-verified ones in
[`sample/labels.json`](../../sample/labels.json). `check` can't find it, because no number, date or
quote is wrong.

### The false alarms

| Cause | Findings |
| --- | --- |
| The Claim compares two Raw Sources | 9 |
| The search missed the passage that supports the Claim | 3 |
| The Claim is about one version of the docs | 2 |

**The Claim compares two Raw Sources.** "The V1 and V2 docs describe the same API" is true, but each
Claim is judged against one Raw Source at a time, and neither document mentions the other. Issue
[#27](https://github.com/amitbaz/llm-wiki-eval/issues/27) has changed this since: such Claims are now
[judged against both together](../how-it-works.md#claims-that-compare-sources). The results on this
page are from before that change.

**The search missed the passage.** The Article says that adding a form takes five steps, and names
them. Both guides list the steps at the top and describe them further down, but the judge was shown
only part of each guide.

**The Claim is about one version.** "The V1 guide also lists a SurveyJS + React Quickstart Template"
is true of V1. It was also judged against the V2 guide, which has no such template, so it was reported
as a Blended Contradiction.

### How the Findings were checked

Ten of the 15 Findings are about Claims that a human had verified in `sample/labels.json`. Claude
compared the other five with the Raw Sources; no human has verified those.

## The benchmark run

`bench` plants known faults in a copy of the wiki and counts how many are caught. This run compares
two retrieval modes, and compares the evaluator with Ragas Faithfulness, using the same model.
[How it works](../how-it-works.md#how-the-benchmark-is-scored) explains the faults and the scores. The
files are in [bench/](bench).

```sh
uv run --extra baselines llm-wiki-eval bench sample --retrieval both --labels sample/labels.json --yes --output docs/results/bench
```

### Against the best-matching passages

This is the default mode, `hybrid`.

| Planted Fault | Evaluator caught | Evaluator precision | Ragas caught | Ragas precision |
| --- | --- | --- | --- | --- |
| Swapped literal | 6 of 10 | 42% | 8 of 10 | 16% |
| Invented claim | 8 of 10 | 42% | 10 of 10 | 19% |
| Negated claim | 6 of 10 | 35% | 9 of 10 | 17% |
| Removed Disputed block | 0 of 9 | 0% | not scored | not scored |

### Against whole Raw Sources

This is `full-context` mode.

| Planted Fault | Evaluator caught | Evaluator precision | Ragas caught | Ragas precision |
| --- | --- | --- | --- | --- |
| Swapped literal | 6 of 10 | 40% | 9 of 10 | 22.5% |
| Invented claim | 7 of 10 | 37% | 10 of 10 | 24% |
| Negated claim | 7 of 10 | 37% | 9 of 10 | 22.5% |
| Removed Disputed block | 0 of 9 | n/a | not scored | not scored |

### What the numbers say

**Ragas catches more, and the evaluator raises fewer false alarms.** Ragas caught 27 of the 30 faults
it can report in `hybrid` mode, and the evaluator caught 20. But 43 sentences Ragas flagged on the
copy with faults were false alarms, against 11 Findings from the evaluator.

**The default mode costs a fifth as much and scores about the same.** The evaluator caught 20 faults in
each mode.

| Mode | Evaluator cost | Ragas cost |
| --- | --- | --- |
| `hybrid` | $0.24 | $0.25 |
| `full-context` | $1.14 | $1.19 |

**No removed Disputed block was caught.** Don't rely on the evaluator to notice that an Article hides
a disagreement between its sources. One likely reason is that many of the statements left behind are
still true, such as "The V1 docs register a custom function with
`FunctionFactory.Instance.register`", so no Raw Source contradicts them. That has not been proven.

**All 4 missed swapped literals are in inline code**, such as `age({birthdate}) >= 57`. The literal
check skips code, so only the LLM could have caught them.

### False alarms on the unmodified copy

| Mode | Evaluator | Ragas |
| --- | --- | --- |
| `hybrid` | 13 of 180 Claims (7%) | 45 of 150 sentences (30%) |
| `full-context` | 13 of 186 Claims (7%) | 36 of 150 sentences (24%) |

The evaluator counts Claims and Ragas counts sentences, so don't compare these percentages directly.
Everything flagged here is taken for a false alarm, so the 13 include the real mistake above, which the
evaluator reported in both modes.

To run it on your own wiki, see [Benchmark the evaluator](../how-to/benchmark.md).
