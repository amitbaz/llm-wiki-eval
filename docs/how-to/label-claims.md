# Label Claims

A labels file holds Claims from your Wiki with the right Verdict for each, so you can
[test the judge](benchmark.md#compare-the-judge-with-your-labeled-claims) on them. A coding agent proposes
the labels and you verify every one, so the judge is not only graded against another model.

You need a coding agent that can use the skills in this repository, such as Claude Code, and a
browser for the review.

## Propose the labels

Open the agent in this repository and ask it to use the `label-claims` skill on your Wiki:

```text
Use the label-claims skill on path/to/wiki-project
```

Choose a stronger model than the one that judges your Claims. The agent proposes about 20 labels,
each with a Verdict, a reason and exact quotes from the Raw Sources.

## Check the file

Check that the labels follow the rules and that their quotes are exact:

```sh
uv run llm-wiki-eval labels validate path/to/wiki-project labels.json
```

This calls no LLM. A valid file gives a count:

```text
21 labels valid, 0 not verified by a human
```

Otherwise it lists every problem and exits 1. The [reference](../reference.md#labels-file) has the
rules a label must meet.

## Review each label

The agent opens a web page that shows each label with its quotes marked in the surrounding text. To
open it yourself:

```sh
uv run python .agents/skills/label-claims/scripts/review_labels.py open path/to/wiki-project labels.json
```

Then, on the page:

1. Approve each label, with a comment if you like, or reject it with a reason.
2. Click **Submit review**.

Your progress is saved in `labels-review.json`, beside the labels file, so you can stop and run the
command again later.

## Finish the rejected labels

Tell the agent you have submitted. It marks the approved labels `verified_by: "human"`, fixes the
rejected ones or answers your objection, and opens the page again for those. Repeat until none are
left.

The file is then ready to
[test the judge](benchmark.md#compare-the-judge-with-your-labeled-claims).
