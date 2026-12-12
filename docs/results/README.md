# Results on the sample wiki

> **Made with the 6-Article version of the sample.** The [sample wiki](../../sample/README.md) has since
> grown to 33 Articles on five topics. These runs cover only its SurveyJS Articles, which have not
> changed. The commands below now judge all 33 Articles, so they cost more and give other numbers.

Two runs on the [sample wiki](../../sample/README.md) show what the evaluator finds and how far to
trust it:

- **`eval`** found the one known mistake in the wiki, for $0.21. It also raised 2 false alarms.
- **`bench`** planted 39 faults. With the default settings, the evaluator caught 21 of the 30 changed
  or invented statements, and none of the 9 removed `Status: Disputed` blocks.

Both ran on 2026-12-12 with Claude Haiku (`claude-haiku-5-5`). Each is one run on one small wiki, and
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
| Claims | about 303 | 214 |
| LLM calls | about 612 | 414 |
| Cost | about $0.10 | $0.21 |
| Duration | about 19 minutes | 10 minutes 46 seconds |

It cost twice the estimate, which
[leaves out some of the work](../how-it-works.md#why-the-estimate-is-rough). The estimate has since
been changed to allow for Comparative Claims and to count tokens better. It now says about $0.15,
because prompts have also been [cached](../how-it-works.md#what-is-cached) since this run; without the
cache it would say $0.24.

### Score per Article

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

### The real mistake

> Full survey results are available as a flat array through getPlainData().

The Article calls the array flat. Both Raw Sources show that an entry can hold a nested `data` array,
so the array isn't flat. The evaluator reported an Unsupported Claim, with the Verdict Contradicted.

This is also the only Contradicted Claim among the 21 human-verified ones in
[`sample/labels.json`](../../sample/labels.json). `check` can't find it, because no number, date or
quote is wrong.

### The false alarms

**"Only" is not in the text.** "The V2 docs give only your own database as a storage option" is true:
the V2 docs name no other option. The judge answered Not Found, because they never say that it is the
only one. It was reported as an Unsupported Claim.

**The Claim is about one version.** "The V1 guide lists a SurveyJS + React Quickstart Template" is true
of V1. It was also judged against the V2 guide, which has no such template, so it was reported as a
Blended Contradiction.

None of the 31 Comparative Claims, such as "The V1 and V2 docs describe the same API", was reported.
They are [judged against both Raw Sources together](../how-it-works.md#claims-that-compare-sources).

### How the Findings were checked

The labels in `sample/labels.json`, all verified by a human, cover all three Findings: the real mistake
in the same words, and the two false alarms in slightly different ones.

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
| Swapped literal | 6 of 10 | 67% | 9 of 10 | 17% |
| Invented claim | 10 of 10 | 71% | 10 of 10 | 18% |
| Negated claim | 5 of 10 | 56% | 9 of 10 | 17% |
| Removed Disputed block | 0 of 9 | n/a | not scored | not scored |

### Against whole Raw Sources

This is `full-context` mode.

| Planted Fault | Evaluator caught | Evaluator precision | Ragas caught | Ragas precision |
| --- | --- | --- | --- | --- |
| Swapped literal | 7 of 10 | 75% | 9 of 10 | 21% |
| Invented claim | 10 of 10 | 77% | 10 of 10 | 23% |
| Negated claim | 8 of 10 | 73% | 10 of 10 | 23% |
| Removed Disputed block | 0 of 9 | n/a | not scored | not scored |

### What the numbers say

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

### False alarms on the unmodified copy

| Mode | Evaluator | Ragas |
| --- | --- | --- |
| `hybrid` | 5 of 210 Claims (2%) | 41 of 150 sentences (27%) |
| `full-context` | 5 of 223 Claims (2%) | 27 of 150 sentences (18%) |

The evaluator counts Claims and Ragas counts sentences, so don't compare these percentages directly.
Everything flagged here is taken for a false alarm, so the 5 include the real mistake above, which the
evaluator reported in both modes.

To run it on your own wiki, see [Benchmark the evaluator](../how-to/benchmark.md).
