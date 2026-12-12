# RAGTruth selection

This folder selects 200 sentences that LLMs wrote from a source text, in which people marked the mistakes.
They test the judge on real mistakes, beside those we plant.

The source texts are not ours to publish, so they are not in this repository. Download them once, which
builds `ragtruth/selection.json`, then run the test:

```sh
uv run python scripts/select_ragtruth.py
uv run llm-wiki-eval labels judge --ragtruth ragtruth/selection.json
```

Git ignores `selection.json`. Don't commit or share it.

The sentences come from the test split of [RAGTruth](https://github.com/ParticleMedia/RAGTruth), pinned to
one commit.

| Marked as | Counts as | Sentences |
| --- | --- | --- |
| Conflicting with the source text | Contradicted | 50 |
| Baseless: the source text doesn't say it | Not Found | 50 |
| Nothing | Supported | 100 |

The texts are news articles and web pages, not Wikis. So the results are reported apart from those on
Labeled Claims.

## How the sentences were chosen

[`scripts/select_ragtruth.py`](../scripts/select_ragtruth.py) chooses them without an LLM.
[`sentences.json`](sentences.json) records the choice: the ID of each response and source text, where
the sentence and its marks start and end, and the label types. The script checks the SHA-256 of what it
downloads, makes the choice again, and stops if either differs from what is recorded. Its rules are:

- Only summaries and answers to questions are used. RAGTruth's third task starts from structured data.
- A sentence is left out if it is about the task or the source text, has fewer than 6 or more than 60
  words, holds both kinds of mark, or holds only part of one.
- The rest are ordered by a hash of their ID, and the first that fit are taken. Each source text is
  used once.

Claude Opus 5.5 (`claude-opus-5-5`) then read every chosen sentence, before the judge had seen any.
[`review.json`](review.json) records what it changed, each with a reason:

- `reworded`: sentences that can't stand alone, such as "He was arrested before it". What is added
  comes from the rest of the LLM's response, and the marked mistake is kept.
- `skipped`: sentences that state nothing to check, so the next one is taken. A mark that looks wrong
  is no reason to skip a sentence.

10 of the baseless marks have `implicit_true` in `selection.json`: the annotators found them true, but
the source text doesn't say so.

## What the results may hold

`labels judge` writes the sentences and Claims it judged, but only the IDs of their source texts. It
leaves out the annotators' notes too, because many quote the source text. To see both while reading a
disagreement, look up the IDs in your `selection.json`. The judge's own reasons can still quote a few
words, so read them before you publish results.

## Licence

RAGTruth is MIT licensed, Copyright (c) 2023 Particle Media. The full licence is in
[LICENSE-ragtruth](LICENSE-ragtruth). Its source texts come from CNN/Daily Mail, MS MARCO and recent
news, whose own terms may apply.
