<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/brand/horizontal-animated-dark.svg">
    <img src="docs/brand/horizontal-animated.svg" alt="llm-wiki-eval logo" width="480">
  </picture>
</p>

# llm-wiki-eval

Read-only evaluator that measures whether an LLM-compiled wiki, built on
[Karpathy's LLM Wiki idea](https://gist.github.com/karpathy/442a6bf555914893e9891c11519de94f),
faithfully reflects its raw sources. Terms are defined in [GLOSSARY.md](GLOSSARY.md).

## Check a wiki

```sh
uv run llm-wiki-eval check path/to/wiki-project
```

The project holds a raw folder of Raw Sources (`.md` files) and a wiki folder of Articles, named
`raw/` and `wiki/` by default. Use `--raw-dir` and `--wiki-dir` for other names. No page format is
required: any link from an Article to a file in the raw folder is a Raw Link, whether it sits in
the body, the frontmatter, a metadata header such as a `Raw:` line, or a `[[wikilink]]`. A
wikilink is matched by file name inside the raw folder. See
[ADR 0004](docs/adr/0004-any-link-into-raw-is-a-raw-link.md).

Reports Structural Defects in `./llm-wiki-eval-report/report.md` and `findings.json`:

- an Article with no Raw Link, a broken Raw Link, or a `Raw:` field link outside the raw folder
- a literal (15+ character quote, ISO date, or specific number such as `10,000`, `2.1.80`,
  `42K`, `99.9%` or `2026`) not found verbatim in the body of the Article's linked Raw Sources
- a Raw Source no Article links to, unless `log.md` records its ingest as "no material"
- index drift: an Article missing from `index.md`, an entry with no Article file, or an
  `Updated` date that differs from the Article's. A Wiki with no index, or an index that links
  to no Markdown file in the wiki folder, gets none of these; dates are compared only where both sides record one.
 Use `--output` to write elsewhere. The wiki
is never written to, so run it from outside the wiki folder or pass `--output`.

## Evaluate faithfulness

```sh
export ANTHROPIC_API_KEY=...
uv run llm-wiki-eval eval path/to/wiki-project
```

Calls an LLM, so it costs money. For each Article with at least one Raw Link, the LLM breaks the
Article into Claims, each tied to the Article text and line it came from (a Claim whose quote
cannot be found is kept without a line). Each Claim is judged against each linked Raw Source as
Supported, Contradicted or Not Found, with a reason. A Claim no linked Raw Source supports is
reported as an Unsupported Claim (unless another Raw Source supports it, see below), with the
Verdict, reason and passage of each linked Raw Source.
A Claim one linked Raw Source supports and another contradicts is reported as a Blended
Contradiction, naming both, unless a `Status: Disputed` block covers it: the block itself or the
paragraph or list directly above it, where the karpathy-llm-wiki skill places it. A Claim
without a line cannot be shown to be covered, so it is reported. Each Article gets a
Faithfulness Score: the share of its Claims that its linked Raw Sources support.

A Claim Not Found in any linked Raw Source gets a second chance before it is reported:

1. The LLM rewords it as a search query, and the Claim is judged again against the passages that
   query finds in the linked Raw Sources. A passage already judged is not judged again.
2. If it is still Not Found, all other Raw Sources are searched, titles and metadata
   headers included, and the Claim is judged against
   the 3 that match best, until one supports it. If one does, the Claim is reported as a
   Misattributed Claim, naming that Raw Source and passage: fix the Article's Raw Links, not the
   Claim. Otherwise it is an Unsupported Claim.

By default a Claim is judged against the passages of each linked Raw Source that match it best:
the Raw Source's title and metadata header plus its 3 best chunks (about 1,000 characters each).
Two searches each propose 3 chunks; the best of each is taken, and Reciprocal Rank Fusion picks the
rest ([ADR 0003](docs/adr/0003-sqlite-not-vector-db.md)): BM25 keyword search in SQLite FTS5, common
words left out, for exact terms, and cosine similarity of embeddings for paraphrases. A Raw Source
of 3 chunks or fewer, or with no chunk sharing a word with the Claim, is judged whole, so a
retrieval miss is not reported as an Unsupported Claim. Which unlinked Raw Sources to judge a Not
Found Claim against is picked by keyword search alone, so that not every Raw Source has to be
embedded.

Embeddings are computed on your CPU by `BAAI/bge-small-en-v1.5`, an English model; no text is sent
to an embedding provider. The model (about 70 MB) is downloaded from Hugging Face on first use and
then works offline. Pass `--full-context`, which needs no model, to judge every Claim against the
full text of each Raw Source instead. `findings.json` records the mode under `retrieval`, and
holds the text of each Raw Source judged whole once, under `raw_sources`.

The default model is Claude Haiku (`claude-haiku-5-5`); pass `--model` for another Anthropic
model. Claims are judged with DeepEval's `FaithfulnessMetric`
([ADR 0002](docs/adr/0002-deepeval-judge-via-private-hooks.md)); DeepEval's telemetry is off and
it does not read `.env` files unless you set `DEEPEVAL_TELEMETRY_OPT_OUT` or
`DEEPEVAL_DISABLE_DOTENV` yourself. Only the Wiki's text and the prompts are sent to the model
provider. `--raw-dir`, `--wiki-dir` and `--output` work as for `check`.

### Cost guard

Before any LLM call, `eval` prints an estimate (Articles, Claims, LLM calls and tokens, cost and
duration) and asks to go on. Claims are guessed before extraction, at about 1.5 per sentence, list
item or table row, so the estimate is rough and errs high. Cost is shown for the models with a
price on record (Claude Haiku, Sonnet and Opus 5.5, Fable 5.2); duration assumes one call at a time.

- `--dry-run` prints the estimate and makes no LLM call; no API key is needed.
- `--yes` (`-y`) judges without asking. Without it, a run whose question cannot be answered (no
  terminal) judges nothing and exits 1.
- `--articles <glob>` judges only Articles whose path from `wiki_root` matches, such as
  `'wiki/tools/*'` (`*` also crosses folders); `--max-articles <n>` judges at most `n` Articles
  that link to a Raw Source, in path order.

After the run, `eval` prints the actual values beside the estimate: Articles, Claims, LLM calls,
input and output tokens as the provider counted them, cost and duration. `findings.json` records
them under `usage` (`cost_usd` is null for a model with no price on record), and `report.md`
shows them in its header.

Hybrid mode counts each Claim against its Raw Source's 3 largest chunks; a Claim sharing no word
with any chunk is judged against the whole Raw Source, which the estimate does not foresee. Nor
does it count the second chance of Claims that are Not Found: for each, one call to reword it, up
to one per linked Raw Source, and up to 3 for the others. Nor does it count embedding: free, but
about 20 chunks a second on a laptop the first time.

### Resume an interrupted run

If `eval` is interrupted (a lost connection, Ctrl-C, a crash), run the same command again. Claims
already extracted and judged are kept, and only the unfinished ones are judged. The estimate still
covers the whole run; `usage` in `findings.json` adds up all attempts, leaving out LLM calls of the
step that was cut short.

A run is the same one if the Wiki, the selected Articles, the models, the retrieval mode and the
`llm-wiki-eval` version are the same. If an Article to judge or any Raw Source changed, `eval`
starts over. Progress is saved as LangGraph checkpoints in the cache directory, one file per run, and deleted
once the reports are written. Checkpoints of a run never finished stay until `cache clear`.

### Cache

The keyword index, the embeddings, the embedding model and the checkpoints live in the platform's
user cache directory (for example `~/Library/Caches/llm-wiki-eval` on macOS,
`~/.cache/llm-wiki-eval` on Linux), or in `$LLM_WIKI_EVAL_CACHE_DIR` if set; never inside the Wiki,
and `eval` and `bench` refuse a cache directory that is. A Raw Source is indexed again only when
its text changes. Each chunk and Claim is embedded once, whichever Wiki it is in, and only
the Raw Sources of the Articles judged are embedded. To remove the cache:

```sh
uv run llm-wiki-eval cache clear
```

It removes only the files llm-wiki-eval made, and refuses a directory without its `CACHEDIR.TAG`.

## Measure the evaluator

```sh
uv run llm-wiki-eval bench sample
```

Plants known faults in a copy of the Wiki, evaluates it, and scores the Findings against the
Answer Key. The Wiki itself is never changed, and no LLM is used to plant. Up to
`--faults-per-type` (10) of each Planted Fault type are placed in Articles that get judged, at
most one per sentence, always the same ones for a given Wiki and `--seed` (0):

| Planted Fault | What is done | Findings that can catch it |
| --- | --- | --- |
| swapped literal | a number or date the Raw Sources hold becomes one no file holds; once those run out, inline code becomes other inline code from the same Article | Unsupported Claim, literal not in Raw Sources |
| invented claim | a sentence naming a city the Wiki never mentions is added | Unsupported Claim |
| negated claim | a "not" is added or removed | Unsupported Claim |
| removed Disputed block | a `Status: Disputed` block is deleted, in an Article with two or more Raw Sources | Blended Contradiction |

A Finding catches a fault when it is of a type in that row and its quoted Article text overlaps the
changed words (for a removed block, the statement it annotated). A Misattributed Claim catches no
fault, since it says the Claim is true; on the unmodified copy it counts as a false alarm.

- **Recall** is the share of the faults caught.
- **Precision** is, of the Findings of the types in that row, the share on a fault of this type;
  Findings on text another type's fault changed are left out; all others, including those with no
  line, are false alarms. A false
  Unsupported Claim counts against all three types it could have reported.
- An unmodified copy is evaluated too. All it reports is taken for a false alarm, so problems the
  Wiki already has lower precision.

- A Disputed block is removed wherever one covers a statement, without knowing whether the statement
  on its own really contradicts a Raw Source, so not every removed block can be caught.

`--retrieval full-context` judges against whole Raw Sources, and `--retrieval both` runs hybrid
and full-context judging on the same faults to compare them. `--model`, `--dry-run`, `--yes`,
`--raw-dir` and `--wiki-dir` work as for `eval`. Results go to `./llm-wiki-eval-bench/` (or
`--output`): `bench.json` with the scores, `answer-key.json` with each fault's type, Article, line
and text, and the reports on both copies under `<mode>/corrupted` and `<mode>/clean`.

### Compare with Ragas

```sh
uv sync --extra baselines
```

With this extra installed, `bench` also runs [Ragas](https://docs.ragas.io) Faithfulness on the same
copies, with the same model, and adds its recall and precision to each table, and `baseline` to
each run in `bench.json`. Without it, `bench` says so and runs the evaluator alone. The extra adds
about 300 MB; `uv sync` removes it again. The estimate includes Ragas: two more LLM calls per
sentence of each copy.

Ragas gives one score per answer and does not say where the problem is, so each sentence a fault can
be planted in is scored as an answer of its own. Its contexts are the passages the retrieval mode
finds for that sentence in the Article's linked Raw Sources. A score below 1.0 flags the sentence:

- A flagged sentence that overlaps a swapped literal, invented claim or negated claim catches it.
- Removed Disputed blocks are not scored for Ragas (`n/a`): it cannot report that Raw Sources
  disagree. A flagged sentence on the statement of one is neither a catch nor a false alarm.
- Any other flagged sentence is a false alarm, and counts against all three types.
- On the unmodified copy the false alarm rate is per sentence, not per Claim.

Ragas runs after the evaluator's own scores are written to `bench.json`, so they are kept if it
fails. Its telemetry is off unless you set `RAGAS_DO_NOT_TRACK=false`.

### Labeled Claims

A labels file holds Claims of a Wiki with the right Verdict for each, so that the evaluator is not
only graded against another model. An agent proposes the labels, with a stronger model than the
judge, and a human verifies every one:

1. Ask any coding agent in this repo to use the `label-claims` skill
   ([`.agents/skills/label-claims`](.agents/skills/label-claims/SKILL.md), linked into
   `.claude/skills/`) on a Wiki. It proposes about 20 labels, each with a Verdict, its reason, exact
   quotes from the Raw Sources, whether it is a Comparative Claim, and in `proposed_by` the model,
   effort and agent that proposed it.
2. Check the file. This needs no LLM, and exits 1 if a label is not valid:

   ```sh
   uv run llm-wiki-eval labels validate path/to/wiki-project labels.json
   ```

   Every `article_quote` must be in its Article and every evidence quote in its Raw Source,
   character for character, and the Article must link to that Raw Source. A Claim may be labeled only once. A Supported or
   Contradicted label needs at least one evidence quote.
3. Review the labels on the web page the skill opens. It shows each label with its quotes marked in
   the surrounding text; approve it, with a comment if you like, or reject it with a reason, and then submit. The agent marks the
   approved labels `verified_by: "human"`, fixes the rejected ones and asks you again about those. To
   open the page yourself:

   ```sh
   uv run python .agents/skills/label-claims/scripts/review_labels.py open path/to/wiki-project labels.json
   ```

   The review is saved beside the labels file, in `labels-review.json`.

`bench --labels labels.json` refuses the file, before any LLM call, unless every label is valid and
has `verified_by: "human"`. It records how many there are of each Verdict under `labels` in
`bench.json`; the scores do not depend on them.

## Sample Wiki

[`sample/`](sample) is a public Wiki of SurveyJS docs from the `V1` and `V2` branches (MIT). CI
runs `check` on it. See [sample/README.md](sample/README.md).

## Credits

The deterministic checks are a native port of `scripts/check_evidence.py` from
[Astro-Han/karpathy-llm-wiki](https://github.com/Astro-Han/karpathy-llm-wiki) (MIT, Copyright (c)
2026 Yuhan Lei), and index drift follows that skill's lint rules. See
[ADR 0001](docs/adr/0001-reimplement-upstream-evidence-checks.md). A parity test runs the upstream
script, kept in [tests/upstream](tests/upstream), on a shared fixture Wiki.

## Develop

```sh
uv sync
uv run ruff check && uv run ruff format --check
uv run pyright
uv run lint-imports
uv run pytest
```

CI runs without the `baselines` extra, which skips `tests/test_ragas_contract.py`. After changing the
Ragas version or `bench/ragas.py`, run the tests with it: `uv run --extra baselines pytest`.
