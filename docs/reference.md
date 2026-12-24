# Reference

This page lists the commands, Findings, output files, cache and environment variables. Run any command
with `--help` for the same options in your terminal. Terms are defined in [GLOSSARY.md](../GLOSSARY.md).

## Wiki layout

A wiki project is a folder with two folders inside:

| Folder | Default name | Holds |
| --- | --- | --- |
| Raw folder | `raw/` | Raw Sources: `.md` files, encoded as UTF-8 |
| Wiki folder | `wiki/` | Articles: `.md` files, encoded as UTF-8 |

`index.md` and `log.md` at the top of the wiki folder are the index and the log, not Articles.

Any link from an Article to a file in the raw folder is a Raw Link, whether it is in the body, the
frontmatter, a metadata header such as a `Raw:` line, or a `[[wikilink]]`. A wikilink is matched by
file name inside the raw folder. [ADR 0004](adr/0004-any-link-into-raw-is-a-raw-link.md) gives the
reasons.

Some Wikis cite source pages instead: an Article in `sources/` of the wiki folder that names exactly
one Raw Source by its path from the wiki project, such as `raw/widgets.md` or
`` `bench/raw/widgets.md` ``, in its text, code or frontmatter. That name is the source page's Raw
Link, and a link from another Article to the source page is a Raw Link to the same Raw Source: a path
link, a `[[wikilink]]` that matches no other Article, or an item of a `sources:` list in frontmatter.
Source pages are judged like other Articles.
[ADR 0012](adr/0012-follow-links-through-source-pages.md) gives the reasons.

## Commands

`uv run llm-wiki-eval --version` prints the installed version.

### `check`

Reports Structural Defects. Calls no LLM.

```sh
uv run llm-wiki-eval check [options] wiki_root
```

| Option | Default | Meaning |
| --- | --- | --- |
| `--wiki-dir` | `wiki` | Folder of Articles, relative to `wiki_root` |
| `--raw-dir` | `raw` | Folder of Raw Sources, relative to `wiki_root` |
| `-o`, `--output` | `./llm-wiki-eval-report` | Folder for the reports; must be outside the wiki and raw folders |

### `eval`

Judges the Claims of each Article against its linked Raw Sources. Calls an LLM. It does not repeat
the checks of `check`, and an Article with no Raw Link is not judged.

```sh
uv run llm-wiki-eval eval [options] wiki_root
```

It takes the options of `check`, and:

| Option | Default | Meaning |
| --- | --- | --- |
| `--model` | `claude-haiku-5-5` | Anthropic model ID that judges Claims |
| `--extraction-model` | the `--model` | Anthropic model ID that extracts Claims from Articles |
| `--dry-run` | off | Print the estimate and make no LLM call |
| `-y`, `--yes` | off | Judge without asking to confirm the estimate |
| `--concurrency` | `4` | The most LLM calls to [make at once](how-to/control-eval-cost.md#make-a-run-faster); the results are the same |
| `--full-context` | off | Judge each Claim against the whole text of each Raw Source |
| `--articles` | all | Judge only Articles whose path from `wiki_root` matches this pattern; `*` also crosses folders |
| `--max-articles` | all | Judge at most this many Articles that link to a Raw Source, in path order |

### `bench`

Scores the evaluator on Planted Faults in a copy of the Wiki. Calls an LLM.

```sh
uv run llm-wiki-eval bench [options] wiki_root
```

It takes `--model`, `--extraction-model`, `--dry-run`, `--yes`, `--concurrency`, `--wiki-dir`,
`--raw-dir` and `--output` like `eval`, except that `--output` defaults to `./llm-wiki-eval-bench`. It also takes:

| Option | Default | Meaning |
| --- | --- | --- |
| `--retrieval` | `hybrid` | `hybrid`, `full-context`, or `both` for one run of each |
| `--faults-per-type` | `10` | Planted Faults of each type except blended contradictions, fewer if the Wiki has no room |
| `--seed` | `0` | Chooses the Planted Faults. Several, separated by commas (`1,2,3`), each plant faults in a copy of their own and share one Unmodified Copy |
| `--labels` | none | Labels file to [compare the judge with](#labels-judge) |
| `--contradictions` | none | [Contradictions file](#contradictions-file) to plant from, all of it, once |

### `contradictions validate`

Checks a [contradictions file](#contradictions-file). Calls no LLM. Takes `--wiki-dir` and `--raw-dir`.

```sh
uv run llm-wiki-eval contradictions validate [options] wiki_root contradictions_file
```

### `compare`

Shows whether a change helped: compares the `bench.json` files of two Benchmarks with the same Planted
Faults. Calls no LLM and needs no API key.

```sh
uv run llm-wiki-eval compare before/bench.json after/bench.json
```

It prints the models of each, then for each retrieval mode both files have:

- overall recall before and after, and whether the difference is
  [larger than chance](how-it-works.md#comparing-two-benchmarks)
- the faults gained and lost, with their Articles
- the false alarms on the Unmodified Copy
- the net change per Article and per fault type

If each file has one mode, those two are compared even when the modes differ. Files are refused when
their Planted Faults differ, or when their `schema_version` is not `2` or `3`: run `bench` again for an
older one. The Ragas baseline is not compared.

### `labels validate`

Checks a [labels file](#labels-file). Calls no LLM. Takes `--wiki-dir` and `--raw-dir`.

```sh
uv run llm-wiki-eval labels validate [options] wiki_root labels_file
```

### `labels judge`

Compares the judge's Verdict with that of each Labeled Claim, of each sentence in a
[RAGTruth selection](#ragtruth-selection), or of both. Calls an LLM. No fault is planted and no Claim
is extracted: each labeled Claim is judged as it is, against the whole text of the Raw Sources its
Article links to.

```sh
uv run llm-wiki-eval labels judge [options] wiki_root labels_file
uv run llm-wiki-eval labels judge [options] --ragtruth FILE
```

Give both to score them in one run. `--ragtruth` takes a selection such as `ragtruth/selection.json`,
which you [build from a download](../ragtruth/README.md) first.

It takes `--model`, `--dry-run`, `--yes`, `--concurrency`, `--wiki-dir`, `--raw-dir` and `--output`
like `eval`, except that `--output` defaults to `./llm-wiki-eval-judge`. The labels file is refused unless every
label is valid, and verified by a human or in a file whose [spot check](#labels-file) passed. The
refusal says what is missing. An interrupted run
[resumes](how-to/control-eval-cost.md#resume-an-interrupted-run) when you run the same command again.

### `cache clear`

Removes the files `llm-wiki-eval` keeps in its [cache](#cache).

```sh
uv run llm-wiki-eval cache clear
```

### Terminal output

In a terminal, results are drawn in panels beside the logo, and `eval` and `bench` show their progress
live. `compare` and the `validate` actions always print plain text. Below 80 columns the side panel is
left out. `bench` needs more room for it: 82 columns, or 99 with Ragas. Panels fit the window they are
printed in; making it narrower afterwards breaks them, so run the command again. `--help` has no panels.

Anywhere else, such as a pipe, a file or CI, the output is plain text. Results go to stdout; progress
and errors go to stderr. Each is drawn or plain depending on where it goes.

### Exit status

| Status | Meaning |
| --- | --- |
| 0 | The command finished, with or without Findings, or it was a dry run |
| 1 | The estimate was not confirmed, or `labels validate` or `contradictions validate` found a file not valid |
| 2 | The command could not run: a wrong option, an unreadable Wiki, a labels file, contradictions file or RAGTruth selection refused by `bench` or `labels judge`, two results `compare` refuses, or a provider error |
| 130 | You stopped the command with Ctrl-C |

## Findings

| Finding | Reported by | Meaning |
| --- | --- | --- |
| Structural Defect | `check` | A problem found without an LLM; the kinds are listed below |
| Unsupported Claim | `eval` | No linked Raw Source supports the Claim: each contradicts it or doesn't back it up |
| Misattributed Claim | `eval` | Only a Raw Source the Article doesn't link to supports the Claim: fix the Raw Links, not the Claim |
| Blended Contradiction | `eval` | One linked Raw Source supports the Claim, another contradicts it, and no `Status: Disputed` block covers it |

### Structural Defects

| `defect` in `findings.json` | Meaning |
| --- | --- |
| `no_raw_link` | The Article links to no Raw Source. Archived Articles are exempt |
| `broken_raw_link` | A Raw Link points to a file that doesn't exist |
| `raw_link_outside_raw` | A link in a `Raw:` field points outside the raw folder |
| `unreferenced_raw_source` | No Article links to the Raw Source, and `log.md` doesn't record it as "no material" |
| `article_not_in_index` | The Article is missing from `index.md` |
| `index_entry_without_article` | `index.md` lists an Article that doesn't exist |
| `stale_index_date` | The `Updated` dates in `index.md` and in the Article differ |

The last three are reported only for a Wiki whose `index.md` links to at least one Markdown file in
the wiki folder. Dates are compared only where both sides record one.

## Report files

`check` and `eval` each write two files with the same content to the output folder, replacing those of
an earlier run. To keep both reports, pass a different `--output` to one of them.

- `report.md`, to read: a count of each Finding, then the Findings by file. For `eval` it also says
  how many Articles were judged, gives the Faithfulness Score and the supported, judged and unjudged
  Claims of each (worst first), and says what is not measured. It lists the Articles and Claims that were
  not judged, the Unchecked Sentences, the Lost Details, and the sentences with nothing to check that hold
  a number, inline code or a negation
- `findings.json`, for programs

Every report says which version of `llm-wiki-eval` wrote it and when the run started. Markdown files say so
at the top, and JSON files in `produced_by`:

| Field of `produced_by` | Meaning |
| --- | --- |
| `version` | The version `llm-wiki-eval --version` prints. Code installed from between two releases has the version of the earlier one |
| `started_at` | When the run started, in UTC, such as `2026-12-12T09:30:00Z`. For a run that was [resumed](how-to/control-eval-cost.md#resume-an-interrupted-run), when it was resumed |

All files of one `bench` run have the same `produced_by`. Files from before it was recorded don't have it.

Fields of `findings.json`:

| Field | Meaning |
| --- | --- |
| `schema_version` | `9`; changes when the format does |
| `produced_by` | The version that wrote the file and when, as above |
| `wiki` | The `wiki_root` you passed |
| `model` | The LLM that judged; null for `check` |
| `extraction_model` | The LLM that extracted the Claims, the same unless you passed `--extraction-model`; null for `check` |
| `retrieval` | `hybrid` or `full_context`; null for `check` |
| `articles_checked` | Number of Articles checked or judged |
| `usage` | Measured Claims, LLM calls, tokens (`input_tokens` includes `cache_write_tokens` and `cache_read_tokens`), `cost_usd` and `duration_seconds`; null for `check` |
| `findings` | The Findings, each with a `type` and a `location` (`path`, `line`) |
| `articles` | For each judged Article: its `faithfulness_score`, the number of `supported_claims`, `judged_claims` and `unjudged_claims`, every judged Claim with its Verdicts or its `joint_verdict` in `claims`, and in `claims_not_judged` every other Claim with a `reason`. The score leaves those out. `unchecked_sentences` and `sentences_with_nothing_to_check` each list sentences with their `text` and `location`; table rows are in neither. `sentences_with_lost_details` lists sentences in the same way, each with its `lost_details`: the numbers, inline code and negations that none of its Claims has |
| `articles_not_judged` | Each Article that could not be judged: its `path` and a `reason`, listed below. Empty for `check` |
| `articles_left_out` | Number of Articles not judged because of `--articles` or `--max-articles` |
| `raw_sources` | The text of each Raw Source that was judged whole, by path |

Values of `reason`:

| `reason` | Meaning |
| --- | --- |
| `no_raw_link` | The Article has no Raw Link |
| `no_existing_raw_source` | None of its Raw Links leads to a Raw Source that exists |
| `cut_off_answer` | The LLM's answer was cut off, even when asked again with room for a longer one |
| `refused_answer` | The LLM refused to answer |
| `unreadable_answer` | The LLM's answer was not in the format asked for |
| `prompt_too_long` | The question did not fit the LLM's context window, for example with `--full-context` |

The last four also apply to Claims. The run goes on after each. A problem that every call
would have, such as a wrong API key, no credit or a lost connection, stops the run instead.

Each Claim has a `comparative` field: whether it is a Comparative Claim. An Unsupported Claim repeats
it. Its `sentence_quoted_instead` is true when the LLM's quote was not in the Article, so that
`article_quote` is the whole sentence. A Comparative Claim judged against two or more Raw Sources together
has no Verdict per Raw Source, but a `joint_verdict`: the `raw_sources` (paths), one `verdict` and its
`reason`. For every other Claim `joint_verdict` is null.

`cost_usd` is null for a model with no price on record. A `line` is null when the Claim's text could
not be found in the Article.

## Bench output

Written to the output folder:

| File | Holds |
| --- | --- |
| `bench.json` | `schema_version` (`3`), [`produced_by`](#report-files), the `model` that judged and the `extraction_model`, the scores of each retrieval mode over all seeds, the [outcome of every Planted Fault](#outcome-of-a-planted-fault), usage, the Ragas `baseline` if installed, `labels` and [`label_counts`](#judge-output) if given, and `wiki_commit` (below) |
| `summary.json` | The totals of `bench.json` only, [safe to publish](#summary-file) for a private Wiki |
| `judge-results.md` | If labels are given: [how the judge did on them](#judge-output) |
| `answer-key.json` | `schema_version` (`3`), [`produced_by`](#report-files), and each Planted Fault: its seed, type, Article, line, and the text before and after |
| `<mode>/corrupted/` | `report.md` and `findings.json` for the copy with faults. With several seeds, one per seed: `<mode>/seed-<seed>/corrupted/` |
| `<mode>/clean/` | The same for the Unmodified Copy |

`<mode>` is `hybrid` or `full_context`. Unlike those of `eval`, these reports include Structural
Defects.

When git tracks a file under the Wiki's folder, `wiki_commit` says which version of the Wiki the run
was on: `sha`, the commit, and `uncommitted_changes`, true when a file under the Wiki's folder
differed from that commit or was not in it. Files git ignores and changes elsewhere in the
repository don't count. When git tracks no file there, as outside a git work tree, in a folder git
ignores or before the first commit, `wiki_commit` is null. `bench` only reads the repository.

### Summary file

`summary.json` holds the totals of `bench.json` and nothing of the Wiki's text: no Planted Fault,
sentence, Claim, quote, path or line. Publish it for a Wiki you keep private. `compare` can't read it;
it needs `bench.json`.

| Field | Meaning |
| --- | --- |
| `schema_version` | `1`; changes when the format does |
| `produced_by` | The version that wrote the file and when, [as in the reports](#report-files) |
| `evaluator_commit` | When `llm-wiki-eval` runs from a git checkout of its source: `sha`, the commit, and `uncommitted_changes`, true when any file of the checkout, such as `pyproject.toml` or `uv.lock`, differed from it or was not in it. Files git ignores don't count. Null for an installed release |
| `wiki` | The name of the Wiki's folder, not its path |
| `wiki_commit` | As in `bench.json` |
| `articles`, `raw_sources` | The number of Articles and of Raw Sources in the Wiki |
| `options` | The judging `model`, the `extraction_model`, `seeds`, `faults_per_type`, the `retrieval` modes, and whether a `labels` and a `contradictions` file were given |
| `runs` | For each retrieval mode: `scores`, which give for each Planted Fault type `planted`, `caught`, `recall`, `false_alarms` and `precision`; and `clean`, which gives the `claims`, the `flagged_claims` and the `false_alarms` of each type of Finding on the Unmodified Copy |

### Outcome of a Planted Fault

In `bench.json`, the `faults` of each run list every Planted Fault of every seed:

| Field | Meaning |
| --- | --- |
| `fault` | The fault as in `answer-key.json`, with its `seed` and, in `location`, its Article |
| `caught_by` | The types of Finding that caught it; empty for a missed fault |
| `lost_at` | Where a missed fault was lost; null for a caught one |

`lost_at` is one of:

| Value | Meaning |
| --- | --- |
| `no_claim` | No Claim was taken from the sentence |
| `detail_left_out` | Claims were taken from the sentence, but none holds what was planted |
| `judge_accepted` | A Claim holds what was planted, and the judge found a Raw Source that supports it |
| `not_judged` | A broken LLM answer left the Article, or a Claim from the sentence, not judged |
| `unclear` | The code can't tell which, for example because the Claim uses other words |

## Judge output

`labels judge` writes two files to the output folder. `bench` with labels writes only the first, and
puts the same numbers under `labels` in `bench.json`.

- `judge-results.md`, to read: the summary, then each disagreement with both Verdicts, the label's
  reason and quotes and the judge's reason. The Raw Sources they were judged against are at the end.
- `judge-results.json`, for programs: `schema_version` (`2`), [`produced_by`](#report-files),
  `model`, `wiki`, `labels`, `label_counts` and `ragtruth`.
  What was not tested is null.

`labels` holds the results on the labels file and `ragtruth` those on RAGTruth. When the file holds
Agent Labels, `labels` counts them together with the Labeled Claims, and `label_counts` tells them
apart:

| Field | Meaning |
| --- | --- |
| `labeled_claims` | Labels a person verified |
| `agent_labels` | Labels no person verified, accepted because the file's spot check passed |
| `spot_check_sampled`, `spot_check_rejected` | Sure labels the person sampled over all rounds of the spot check, and how many of them they rejected; null without a spot check |

`judge-results.md` and the summary printed after the run then say "Agent Labels, not checked by a
person", with the sampled and rejected counts. `label_counts` is null without labels, and missing from
results written before it was added, when every label was a Labeled Claim; `compare` still reads
those.

`labels` and `ragtruth` They have the same
fields, where a RAGTruth sentence counts as a label:

| Field | Meaning |
| --- | --- |
| `claims`, `verdicts` | Number of labels, in total and of each Verdict |
| `unsupported`, `unsupported_caught`, `caught_share` | Claims labeled Contradicted or Not Found, and how many the judge did not call Supported |
| `supported`, `supported_passed`, `passed_share` | Claims labeled Supported, and how many the judge called Supported |
| `contradicted_as_not_found`, `not_found_as_contradicted` | Claims that were caught, but as the wrong kind |
| `unjudged_claims`, `claims_not_judged` | Claims a broken LLM answer left without a Verdict, each with its `reason`. They are in `claims` and `verdicts`, but in no other count |
| `disagreements` | Each Claim on which the Verdicts differ: `expected` and `judged`, the label's `expected_reason` and `evidence`, the judge's `verdicts` or `joint_verdict`, and `agent_label`: whether the label is an Agent Label, which no person verified. `judge-results.md` says so beside the label |
| `raw_sources` | The text of each Raw Source a disagreement was judged against, by path. Always empty for RAGTruth, whose texts are only named, by ID |
| `usage` | Measured LLM calls, tokens, cost and duration |

A share is null when no such label was judged.

## RAGTruth selection

A JSON file of sentences that LLMs wrote, with the mistakes people marked in them. Build
`ragtruth/selection.json` as [its README](../ragtruth/README.md) says; it isn't in the repository,
because the source texts are not ours to publish. It has `schema_version` (`1`), `dataset`,
`commit`, `licence`, `sources` and `sentences`. Each of the `sources`, by ID, has its `task`
(`Summary` or `QA`), the `question` or null, and the `text` to judge against.

Fields of a sentence:

| Field | Meaning |
| --- | --- |
| `response`, `start` | RAGTruth's ID of the LLM's response, and where in it the sentence starts |
| `model` | The LLM that wrote it |
| `source` | ID of its source text |
| `marks` | The marked mistakes, each with `label_type`, `text`, the annotator's `note` and `implicit_true`. Empty if nothing was marked |
| `sentence` | The sentence as the LLM wrote it |
| `claim` | The Claim to judge: the sentence, or a rewording that can stand alone |
| `rewording` | Why it was reworded; null if it was not |

A sentence marked as a conflict counts as Contradicted, one marked as baseless as Not Found, and one
without marks as Supported. One with marks of both kinds is refused.

## Labels file

A JSON file with `schema_version` (`1` or `2`) and `labels`, a list of at least one label.
[`sample/labels.json`](../sample/labels.json) is a complete example. Version `2` adds the optional
`unsure` field of a label and the optional `spot_check` of the file; a version `1` file reads as
before. Fields of a label:

| Field | Meaning |
| --- | --- |
| `claim` | The Claim, which can be labeled only once per Article |
| `article` | The Article's path from the project folder |
| `article_quote` | Text of the Article that states the Claim, character for character |
| `comparative` | Whether it is a Comparative Claim: `true` or `false` |
| `verdict` | `supported`, `contradicted` or `not_found`, over all linked Raw Sources |
| `reason` | Why the Verdict is right |
| `evidence` | A list of `raw_source` and `quote`, character for character; may be empty only for `not_found`. The Article must link to each Raw Source, and to at least one |
| `proposed_by` | The `model` and `agent` that proposed the label, and optionally its `effort` |
| `verified_by` | `"human"` once a person has verified the label, otherwise null |
| `unsure` | Why the agent is unsure of the Verdict, or null or left out when it is sure. Version `2` only |

`spot_check` records how a person checked the agent's sure labels, to turn them into Agent Labels
(see [GLOSSARY.md](../GLOSSARY.md)). Version `2` only:

```json
"spot_check": {
  "seed": 7,
  "rounds": [
    { "sampled": [0, 3, 4, 9], "rejected": 3, "pool": "5d1f…" },
    { "sampled": [1, 2, 5, 8], "rejected": 0, "pool": "a07c…" }
  ]
}
```

| Field | Meaning |
| --- | --- |
| `seed` | A whole number that chooses the sure labels each round samples, so anyone can draw the same sample again |
| `rounds` | One entry per round, oldest first; may be empty before the first |
| `rounds[].sampled` | The positions in `labels` of the sure labels sampled, counted from 0: 20, or all not sampled before if fewer remain |
| `rounds[].rejected` | How many of them the person rejected |
| `rounds[].pool` | A SHA-256 digest, in 64 lowercase hex digits, of the sure labels this and earlier rounds left unsampled, by position and content (all but `verified_by`), as they were when the sample was drawn. They are the labels the round vouches for as Agent Labels |

Rounds store positions in `labels`, so once a spot check has started, labels may only be appended at
the end: never reorder, insert or remove them.

`labels validate` refuses a record with a position that is not a label, an unsure label in a sample, a
label sampled twice, a round of more than 20, more rejected than sampled, or a round without a valid
`pool`. It says whether the spot check passed: it passes when a person verified every unsure label,
the latest round rejected at most 2 of its sample, no sure label left unsampled was added or changed
since the latest round (its `pool` still matches), and a person has since approved every label
rejected in any round. A sampled label not verified by a person counts as rejected, so a label a
person rejected never counts as an Agent Label. With more than 2 rejected, or once sure labels are
added or changed, the next round samples sure labels not sampled before.

`labels judge` and `bench --labels` accept a file whose labels a person all verified, or whose spot
check passed; the labels no person verified then count as Agent Labels. They refuse any other file,
saying what is missing: the labels not verified when there is no spot check, or why the spot check
has not passed.

Unknown fields are refused.

## Contradictions file

A JSON file with `schema_version` (`1`) and `contradictions`, a list of at least one entry:

```json
{
  "schema_version": 1,
  "contradictions": [
    {
      "statement": "The lid is painted green.",
      "article": "wiki/press/alpha.md",
      "after": "The trays are emptied weekly.",
      "supported_by": { "raw_source": "raw/press/one.md", "quote": "a green lid" },
      "contradicted_by": { "raw_source": "raw/press/two.md", "quote": "The lid is grey" },
      "proposed_by": { "model": "some-model-1", "agent": "codex" },
      "verified_by": null
    }
  ]
}
```

| Field | Meaning |
| --- | --- |
| `statement` | The sentence to plant, on one line. It must not name its Raw Source or already be in the Article, and can be given only once per Article |
| `article` | The Article's path from the project folder |
| `after` | Text that is in the Article once, character for character. The statement goes right after it, so it must end where a sentence of a paragraph or list item ends, and no `Status:` block may cover it |
| `supported_by`, `contradicted_by` | The `raw_source` on each side and a `quote` from it, character for character. They must be two Raw Sources the Article links to |
| `proposed_by` | The `model` and `agent` that proposed the entry, and optionally its `effort` |
| `verified_by` | `"human"` once a person has verified the entry, otherwise null |

Unknown fields are refused. `bench` also refuses entries no human has verified;
`contradictions validate` only counts them. Code finds a Raw Source's file name in a statement, but
not other ways to name it, so check for those yourself.

## Cache

The cache holds the keyword index, the embeddings, the embedding model and the progress of unfinished
`eval`, `bench` and `labels judge` runs, with Claims and Verdicts. It is in your user cache folder, unless
`LLM_WIKI_EVAL_CACHE_DIR` is set:

| Platform | Folder |
| --- | --- |
| macOS | `~/Library/Caches/llm-wiki-eval` |
| Linux | `~/.cache/llm-wiki-eval` |

`eval`, `bench` and `labels judge` refuse a cache folder inside the Wiki. `cache clear` removes only the files
`llm-wiki-eval` made, and refuses a folder without its `CACHEDIR.TAG`. The progress of a run is
deleted when its reports are written; that of a run you never finish stays until `cache clear`.

## Environment variables

| Variable | Effect |
| --- | --- |
| `ANTHROPIC_API_KEY` | API key for `eval`, `bench` and `labels judge`; not needed for a dry run |
| `LLM_WIKI_EVAL_CACHE_DIR` | Cache folder to use instead of the default |
| `NO_COLOR` | Set to any value for output without colours and the logo |
| `DEEPEVAL_TELEMETRY_OPT_OUT` | Set to `1` by default, which turns DeepEval's telemetry off; a value you set is kept |
| `DEEPEVAL_DISABLE_DOTENV` | Set to `1` by default, so DeepEval reads no `.env` file; a value you set is kept |
| `RAGAS_DO_NOT_TRACK` | Ragas telemetry is off unless you set this to `false` |

## Models with a known price

Cost is shown for `claude-haiku-5-5`, `claude-sonnet-5-5`, `claude-opus-5-5` and `claude-fable-5-2`,
at the prices of December 2026. Other Anthropic models work, with the cost shown as unknown.
