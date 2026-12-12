# Changelog

Changes that users of llm-wiki-eval will notice, newest first. The format follows
[Keep a Changelog](https://keepachangelog.com), and versions follow
[Semantic Versioning](https://semver.org).

## Unreleased

### Added

- `eval`, `bench` and `labels judge` make several LLM calls at once, 4 unless you pass
  `--concurrency`. The results and the cost are the same. With 16, a `bench` that took 2 hours is
  estimated at about 8 minutes. When Anthropic is overloaded or you are over your rate limit, calls are
  made again for a few minutes before the run stops
  ([#79](https://github.com/amitbaz/llm-wiki-eval/issues/79)).
- The review page of the `label-claims` skill also opens a contradictions file, so you can approve or
  reject each statement with both quotes in view
  ([#71](https://github.com/amitbaz/llm-wiki-eval/issues/71)).
- `eval` and `bench` accept `--extraction-model`, to extract Claims with another model than the one
  that judges them. `--model` still sets both when it is the only one given. The estimate and the
  recorded cost price each model's calls, and `findings.json` and `bench.json` record both models
  ([#63](https://github.com/amitbaz/llm-wiki-eval/issues/63)).
- `bench --contradictions FILE` plants statements that one linked Raw Source supports and another
  contradicts. An agent can propose them, but a human must verify each one. `contradictions validate`
  checks the file without running `bench`
  ([#66](https://github.com/amitbaz/llm-wiki-eval/issues/66)).
- `compare` shows whether a change to the evaluator helped. It takes two `bench.json` files with the
  same Planted Faults and shows the faults gained and lost, recall and false alarms, the net change per
  Article, and whether the difference is larger than chance. It calls no LLM
  ([#65](https://github.com/amitbaz/llm-wiki-eval/issues/65)).
- `labels judge` compares the judge's Verdict with each of your Labeled Claims, without planting
  faults. It shows the share of unsupported Claims caught and of supported Claims passed, and lists
  every disagreement ([#67](https://github.com/amitbaz/llm-wiki-eval/issues/67)).
- `labels judge --ragtruth` tests the judge on 200 sentences from RAGTruth, in which people marked real
  LLM mistakes. The results are reported apart from those on Labeled Claims, and no Wiki is needed.
  Build the selection first with `scripts/select_ragtruth.py`, since its texts are not in the repository
  ([#68](https://github.com/amitbaz/llm-wiki-eval/issues/68)).
- `bench --seed` accepts several seeds, such as `--seed 1,2,3`. Each plants its own faults, and the
  unmodified copy is judged only once ([#64](https://github.com/amitbaz/llm-wiki-eval/issues/64)).
- `bench` shows where each missed fault was lost: no Claim was taken from the sentence, the Claim left
  out the planted detail, or the judge accepted the Claim. `bench.json` lists the outcome of every
  Planted Fault ([#64](https://github.com/amitbaz/llm-wiki-eval/issues/64)).
- An interrupted `bench` or `labels judge` resumes where it stopped when you run the same command again,
  including the Ragas baseline. A finished run is never reused. Stopping a run with Ctrl-C now says how to
  resume it, and exits with status 130 ([#78](https://github.com/amitbaz/llm-wiki-eval/issues/78)).
- `eval` now accounts for every sentence of an Article. The LLM is asked once more about any it
  skipped, and the report and `findings.json` list what is still left as Unchecked Sentences. In the
  Benchmark this changes results, but not which faults are planted
  ([#73](https://github.com/amitbaz/llm-wiki-eval/issues/73)).
- `eval` now looks for numbers, inline code and negations of a sentence that none of its Claims has.
  The LLM is asked about them in the same second call, and the report and `findings.json` list what is
  still lost as Lost Details. Other lost details, such as a condition, are not found
  ([#74](https://github.com/amitbaz/llm-wiki-eval/issues/74)).
- `eval` now says what it did not check. `report.md` and `findings.json` list the Articles that were
  not judged, with the reason, and show how many Claims were judged and supported beside each
  Faithfulness Score. The report also says that Omissions are not measured
  ([#60](https://github.com/amitbaz/llm-wiki-eval/issues/60)).
- A new page, [Strengths and limits](docs/strengths-and-limits.md), says what the evaluator does well,
  where its limits are, and what to check by hand. The README has a short version
  ([#58](https://github.com/amitbaz/llm-wiki-eval/issues/58)).

### Changed

- The sample wiki has 33 Articles on five topics instead of 6 on one, and includes transcripts and
  Articles with more than two Raw Sources. `eval sample` is now estimated at about $0.73, and cost $0.98
  in the last recorded run
  ([#69](https://github.com/amitbaz/llm-wiki-eval/issues/69)).
- **Breaking:** `bench` no longer plants faults by deleting `Status: Disputed` blocks, which often
  left only true statements. In the output files the fault type `removed_disputed_block` is replaced
  by `blended_contradiction`, shown as `n/a` unless you pass `--contradictions`. The same seed now
  plants different faults than in 0.1.0 ([#66](https://github.com/amitbaz/llm-wiki-eval/issues/66)).
- **Breaking:** `bench.json` and `answer-key.json` now have `schema_version` 2. In scripts that read
  them, replace `seed` with `seeds`, a list
  ([#64](https://github.com/amitbaz/llm-wiki-eval/issues/64)).
- **Breaking:** `bench --labels` makes the same comparison as `labels judge`, instead of only counting
  the labels. This adds at least one LLM call per label; leave out `--labels` to avoid it. `labels` in
  `bench.json` has new fields for it, and the disagreements are in `judge-results.md`
  ([#67](https://github.com/amitbaz/llm-wiki-eval/issues/67)).
- **Breaking:** A labels file is refused when a label's Article links to no Raw Source, since there is
  nothing to judge the Claim against. Remove such labels, or add a Raw Link to the Article
  ([#67](https://github.com/amitbaz/llm-wiki-eval/issues/67)).
- `bench` calls the copy without Planted Faults the unmodified copy everywhere, no longer also the clean
  copy. Its output folder is still `clean/`
  ([#58](https://github.com/amitbaz/llm-wiki-eval/issues/58)).
- The published results in `docs/results/` now start with a Benchmark of the 33-Article sample and the
  Held-out Wiki, with about 160 Planted Faults each. The older `bench` files moved to
  `docs/results/bench-6-articles/` ([#72](https://github.com/amitbaz/llm-wiki-eval/issues/72)).
- The published results now include the new extraction. It caught 152 of 159 Planted Faults on the sample,
  up from 133 and 136, and 156 of 161 on the Held-out Wiki, up from 141. `eval` takes more Claims from an
  Article, so it costs about half as much again: $0.030 per Article on the sample. Claude Sonnet was not
  shown to extract better than Claude Haiku, which stays the default
  ([#75](https://github.com/amitbaz/llm-wiki-eval/issues/75)).
- The published results on the 6-Article sample were recorded again, now that Comparative Claims are
  judged in a new way ([#49](https://github.com/amitbaz/llm-wiki-eval/issues/49)).
- Judge prompts about the same Raw Source text now use Anthropic's prompt cache, so `eval`,
  `bench` and `labels judge` cost less. For this, the prompt for Comparative Claims now puts the Raw
  Sources before the Claim, which can change Verdicts. `usage` in the JSON output has two new fields,
  `cache_write_tokens` and `cache_read_tokens`
  ([#62](https://github.com/amitbaz/llm-wiki-eval/issues/62)).

### Fixed

- `report.md` lists the sentences that the LLM said have nothing to check but that hold a number, inline
  code or a negation, since the LLM may be wrong
  ([#58](https://github.com/amitbaz/llm-wiki-eval/issues/58)).
- `bench` no longer counts sentences that the Ragas baseline could not score as "not flagged". They are
  left out of its false alarm rate, and their number is shown and recorded as `sentences_not_scored`
  ([#58](https://github.com/amitbaz/llm-wiki-eval/issues/58)).
- Resuming `eval`, `bench` or `labels judge` no longer pays again for the first answers about a Claim that
  was cut short between two Raw Sources, and counts them in the recorded cost. A run interrupted before
  you update starts over ([#58](https://github.com/amitbaz/llm-wiki-eval/issues/58)).
- Without an API key, `eval`, `bench` and `labels judge` now say to set `ANTHROPIC_API_KEY` and stop
  before they start, instead of showing a Python traceback
  ([#58](https://github.com/amitbaz/llm-wiki-eval/issues/58)).
- A question that is too long for the model no longer stops the run. Its Claim or Article is shown as
  not judged, with the reason `prompt_too_long`
  ([#58](https://github.com/amitbaz/llm-wiki-eval/issues/58)).
- `bench` no longer counts a Planted Fault as caught by a Claim about another part of its sentence when
  the LLM's quote was not in the Article. `findings.json` marks such Claims with
  `sentence_quoted_instead` ([#58](https://github.com/amitbaz/llm-wiki-eval/issues/58)).
- A long Article is no longer left out because the LLM's answer was cut off. The question is asked once
  more with room for a longer answer
  ([#75](https://github.com/amitbaz/llm-wiki-eval/issues/75)).
- The cost estimate of `eval` and `bench` now allows for Comparative Claims, which are judged
  against the whole text of all linked Raw Sources
  ([#55](https://github.com/amitbaz/llm-wiki-eval/issues/55)).
- The estimate also counts tokens, Claims and time the way recorded runs measured them, and allows for
  the prompt cache. For the 6-Article sample wiki it says about $0.16; without the cache it
  would say $0.24, and a run measured $0.21 ([#62](https://github.com/amitbaz/llm-wiki-eval/issues/62)).
- A cut-off, refused or unreadable LLM answer no longer stops `eval`, `bench` or `labels judge`. The
  Article or Claim is shown as not judged, with the reason, and is left out of the scores. Resuming
  does not ask the same question again ([#61](https://github.com/amitbaz/llm-wiki-eval/issues/61)).

## 0.1.0 - 2026-12-12

First release.

### Added

- `check` finds problems without calling an LLM: missing or broken links to Raw Sources, numbers,
  dates and quotes that the linked Raw Sources don't contain, unused Raw Sources, and an index that
  no longer matches its Articles.
- `eval` judges each Claim against the Raw Sources its Article links to, using an Anthropic model. It
  reports Unsupported Claims, Misattributed Claims and Blended Contradictions, and gives each Article
  a Faithfulness Score.
- `eval` prints a cost estimate and asks before it starts. `--dry-run` stops at the estimate, and
  `--articles` and `--max-articles` limit what is judged.
- An interrupted `eval` resumes where it stopped when you run it again.
- `bench` plants known faults in a copy of a Wiki and measures how many the evaluator catches, with
  an optional Ragas baseline.
- `labels validate` checks a file of human-verified Claims.
- `cache clear` removes the files the tool keeps in its cache.
- `--version` prints the installed version.
- Every run of `check` and `eval` writes `report.md` to read and `findings.json` for programs.

### Known issues

- The published results in `docs/results/` were recorded before Comparative Claims were judged in a
  new way, so this version's results will differ
  ([#49](https://github.com/amitbaz/llm-wiki-eval/issues/49)).
