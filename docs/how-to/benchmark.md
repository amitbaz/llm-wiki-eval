# Benchmark the evaluator

`bench` plants known faults in a copy of a Wiki, evaluates the copy, and counts how many faults were
caught. Use it to see what the evaluator catches, or to compare models and retrieval modes.
Your Wiki is not changed.

It judges two copies of the whole Wiki, so it costs at least twice as much as `eval`. Each
extra [seed](#plant-other-faults) adds a copy. If it is interrupted, run the same command again to
[resume it](control-eval-cost.md#resume-an-interrupted-run).

## Run it

1. Set your API key:

   ```sh
   export ANTHROPIC_API_KEY=your_api_key_here
   ```

2. See the estimate:

   ```sh
   uv run llm-wiki-eval bench sample --dry-run
   ```

3. Run it, and confirm when asked:

   ```sh
   uv run llm-wiki-eval bench sample
   ```

It shows a table per retrieval mode, with the recall and precision of each Planted Fault type, then
[where the missed faults were lost](../how-it-works.md#where-a-miss-was-lost) and how many Claims
were flagged on the unmodified copy.

- **Recall** is the share of the planted faults that were caught. Low recall means missed mistakes.
- **Precision** is the share of the reported Findings that were about a planted fault. Low precision means
  false alarms.

[Strengths and limits](../strengths-and-limits.md#two-words-recall-and-precision) has an example of both.
Read [how the scores are counted](../how-it-works.md#how-the-benchmark-is-scored) before you compare
numbers: problems the Wiki already has lower its precision.

The scores and the list of planted faults are written to `./llm-wiki-eval-bench/`. The
[reference](../reference.md#bench-output) describes the files.

## Compare retrieval modes

Run the same faults against the best-matching passages and against whole Raw Sources:

```sh
uv run llm-wiki-eval bench sample --retrieval both
```

## Check whether a change helped

Run `bench` before and after the change, with the same Wiki, seeds and number of faults per type, and
keep both results:

```sh
uv run llm-wiki-eval bench sample --seed 1,2,3 --output before
# make the change
uv run llm-wiki-eval bench sample --seed 1,2,3 --output after
uv run llm-wiki-eval compare before/bench.json after/bench.json
```

`compare` is free. It shows the faults gained and lost, and says whether the difference in recall is
[larger than chance](../how-it-works.md#comparing-two-benchmarks).

## Plant other faults

The same Wiki and seed always give the same faults. Change the seed for different ones, or the number
per type:

```sh
uv run llm-wiki-eval bench sample --seed 1 --faults-per-type 20
```

To depend less on one lucky choice, give several seeds. Each plants its own faults in its own copy, and
the unmodified copy is judged only once:

```sh
uv run llm-wiki-eval bench sample --seed 1,2,3
```

If the Wiki has room for fewer, `bench` plants what fits and prints a note. The sample wiki has room for
at least 60 of each type, not counting contradictions, so `--faults-per-type 50` plants 150 faults.

## Plant contradictions

`bench` can't invent a statement on which your Raw Sources disagree, so without a file of them it shows
blended contradictions as `n/a`.

1. Write the file, or have an agent propose one. Each entry is a statement that one Raw Source
   supports and another contradicts, with a quote for each side and the place in the Article where it
   goes. The [reference](../reference.md#contradictions-file) has an example and describes the fields.

2. Check it. This calls no LLM:

   ```sh
   uv run llm-wiki-eval contradictions validate path/to/wiki-project contradictions.json
   ```

3. Verify every entry yourself on a web page, which shows both quotes in their sources and the
   statement in its Article:

   ```sh
   uv run python .agents/skills/label-claims/scripts/review_labels.py open path/to/wiki-project contradictions.json
   ```

   Check that the two quotes disagree about the statement, and that it doesn't say which source
   it comes from: "The V1 guide imports X" is true even when V2 differs. Verify before you run `bench`,
   so that its results can't influence your choice.

   Once you have submitted the review, record it. This marks the approved entries
   `verified_by: "human"` and lists the rejected ones, to fix or remove:

   ```sh
   uv run python .agents/skills/label-claims/scripts/review_labels.py apply contradictions.json
   ```

4. Pass the file to `bench`:

   ```sh
   uv run llm-wiki-eval bench path/to/wiki-project --contradictions contradictions.json
   ```

All entries are planted, once each, whatever the number of faults per type or of seeds.

## Compare with Ragas

[Ragas](https://docs.ragas.io) Faithfulness is an off-the-shelf metric you can score on the same
copies, with the same model that judges the Claims.

1. Install it. This adds about 300 MB:

   ```sh
   uv sync --extra baselines
   ```

2. Run `bench` as before. Its recall and precision are added to each table, and its calls to the
   estimate.

To remove Ragas again, run `uv sync`. Ragas scores sentences, not Claims, so the two are not measured
in quite the same way: see
[how Ragas is compared](../how-it-works.md#how-ragas-is-compared).

## Compare the judge with your Labeled Claims

Planted Faults test the whole evaluator. Labeled Claims test the judge by itself, on Claims whose right
Verdict a human has verified. To make a labels file, see [Label Claims](label-claims.md).

1. Run only this comparison, which judges nothing but the labeled Claims. It shows an estimate and asks
   before it starts:

   ```sh
   uv run llm-wiki-eval labels judge sample sample/labels.json
   ```

2. Read the two shares together. A judge that always says Supported passes every supported Claim, but
   catches no unsupported one.

   - **Unsupported Claims caught** are those labeled Contradicted or Not Found that the judge did not
     call Supported. Calling one Not Found when it is Contradicted, or the reverse, still catches it,
     and is counted on a line of its own.
   - **Supported Claims passed** are those labeled Supported that the judge called Supported.

3. Open `./llm-wiki-eval-judge/judge-results.md` to see who was wrong in each disagreement.

Each Claim is judged against whole Raw Sources, so a mistake is the judge's and not the search's.

To test the judge on real mistakes made by LLMs too, add the [RAGTruth selection](../../ragtruth/README.md).
The first command downloads its texts, which are not in the repository:

```sh
uv run python scripts/select_ragtruth.py
uv run llm-wiki-eval labels judge sample sample/labels.json --ragtruth ragtruth/selection.json
```

Its results are shown apart, since its sentences come from news and web pages rather than a Wiki. Leave
out the Wiki and its labels to run it alone.

To add the comparison with your labels to a benchmark, pass the file to `bench`:

```sh
uv run llm-wiki-eval bench sample --labels sample/labels.json
```

`bench` and `labels judge` refuse the file, before any LLM call, unless every label is valid and verified
by a human.
