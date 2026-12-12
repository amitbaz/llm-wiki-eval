# Control the cost of an eval

`eval` pays for at least one LLM call per Claim per linked Raw Source, except that a Claim comparing
several linked Raw Sources takes one. These steps show how to see the cost first, judge less, and
avoid paying twice after an interruption.

## See the estimate without paying

```sh
uv run llm-wiki-eval eval path/to/wiki-project --dry-run
```

This makes no LLM call and needs no API key. For the sample wiki it prints this, in a panel if you run it
in a terminal:

```text
Estimate for claude-haiku-5-5 (Claims guessed from sentences, before extraction):
  Articles:  33
  Claims:    about 957
  LLM calls: about 2468 (8.6M input, 4.2M of it cached, 441K output tokens)
  Cost:      about $0.73
  Duration:  about 16 minutes, making up to 4 LLM calls at once
  Not counted: for each Claim Not Found in its linked Raw Sources, up to 4 more LLM calls plus one per linked Raw Source.
  Assumed: 15% of the Claims in an Article with two or more linked Raw Sources are Comparative Claims, each taking one LLM call with the whole text of all of them.
Dry run: no LLM call made.
```

**Expect to pay more than it says.** The [last recorded run](../results/README.md#the-new-extraction) on the
sample wiki cost $0.98 instead of $0.73, because it found 1279 Claims instead of 957. The Claim count is
a guess made from the text, and so is the share of
[Comparative Claims](../how-it-works.md#claims-that-compare-sources), which have longer prompts. The extra
calls for Claims that are Not Found are not counted.

An older run, when the sample wiki had 6 Articles, found 214 Claims, made 414 LLM calls, cost $0.21 and
took about 11 minutes, one call at a time. That was before
[prompts were cached](../how-it-works.md#what-is-cached). The estimate for those 6 Articles is now $0.16,
and would be $0.24 without the cache.
[How it works](../how-it-works.md#why-the-estimate-is-rough) explains the rest.

## Judge fewer Articles

Judge only the Articles whose path matches a pattern:

```sh
uv run llm-wiki-eval eval path/to/wiki-project --articles 'wiki/tools/*'
```

Quote the pattern so that your shell doesn't expand it. It is matched against the path from the
project folder, and `*` also crosses folders.

Or judge the first few Articles in path order:

```sh
uv run llm-wiki-eval eval path/to/wiki-project --max-articles 5
```

With both options, the pattern is applied first.

## Choose the model

Claude Haiku (`claude-haiku-5-5`) is the default. To judge with another Anthropic model, pass its
ID, and compare the estimates before you pay:

```sh
uv run llm-wiki-eval eval path/to/wiki-project --model claude-sonnet-5-5 --dry-run
```

For a model with no price on record, the cost is shown as unknown. The
[reference](../reference.md#models-with-a-known-price) lists the models with one.

`--model` sets the model for the whole run. To change only the model that extracts the Claims from
each Article, pass `--extraction-model`:

```sh
uv run llm-wiki-eval eval path/to/wiki-project --extraction-model claude-sonnet-5-5 --dry-run
```

Extraction usually takes one or two LLM calls per Article, and judging at least one per Claim, so a stronger
model costs much less for extraction than for both. The estimate and the recorded cost count each
model's calls at its own price.

In the [recorded runs](../results/README.md#the-new-extraction) on the sample, `eval` cost $0.058 per
Article with Claude Sonnet extracting, instead of $0.030. It caught 155 of 159 Planted Faults instead of
152. That gain is not larger than chance, so Haiku stays the default.

## Run without the question

`eval` asks `Judge these Articles? [y/N]` after the estimate. In a script or CI there is nobody to
answer, so it judges nothing and exits 1. Pass `--yes` to start at once:

```sh
uv run llm-wiki-eval eval path/to/wiki-project --yes
```

## Make a run faster

Most of a run is spent waiting for answers, so `eval`, `bench` and `labels judge` make 4 LLM calls at
once. If your [rate limits](https://platform.claude.com/docs/en/api/rate-limits) allow more, raise it:

```sh
uv run llm-wiki-eval eval path/to/wiki-project --concurrency 16
```

This changes neither the results nor the cost. The estimated duration allows for it.

When Anthropic answers that you are over your rate limit, or that it is overloaded, the call is made
again after the time Anthropic asks for. The run stops only when that goes on for minutes. If that keeps
happening, pass a lower number. `--concurrency 1` makes one call at a time, in the order of the Articles.

## Resume an interrupted run

If a run stops early (a lost connection, Ctrl-C, a crash), run the same command again. Claims that
were already judged are kept, and only the rest are judged. The estimate still covers the whole run,
so less is left than it says.

A cut-off, refused or unreadable LLM answer, or a question too long for the LLM, does not stop the run.
The report lists the Article or Claim as not judged, and resuming does not ask about it again. To ask
again, run `eval` again once it has finished.

Resuming works for `bench` and `labels judge` too. A finished run is never reused: running the same command
again judges everything again, so two runs of one Benchmark are independent.

`eval` starts over instead of resuming if any of these changed:

- the text of a selected Article or of any Raw Source
- the Articles selected
- the model that judges or the one that extracts, or whether `--full-context` is passed
- the path of the wiki project
- the prompts or the version of `llm-wiki-eval`

`bench` and `labels judge` also start over if the labels, the RAGTruth selection, the contradictions, any
other option that changes what is judged, or the `--output` folder changed. The Ragas baseline of `bench`
resumes in the same way, sentence by sentence, unless its version changed.

Every answer is saved as it arrives, so only calls that were still waiting for one are made again, and may
be paid for twice. Ragas is the exception: the sentence that was cut short is scored again. You can resume
with another `--concurrency`. The recorded usage, cost and time include the work finished before the
interruption.

To start over on purpose, run `llm-wiki-eval cache clear` first. This also removes the rest of the
[cache](../reference.md#cache).
