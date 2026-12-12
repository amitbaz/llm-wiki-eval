# Uses of the Held-out Wiki

Every run of `eval` or `bench` on this Wiki, oldest first, including runs that failed or showed no
change. [The rules](../CONTRIBUTING.md#use-the-held-out-wiki) explain why.

- **Date:** the day of the run, as YYYY-MM-DD.
- **Version:** the commit of the evaluator, and the models if they were not the defaults.
- **Result:** the command's options, recall for each type of Planted Fault, and false alarms.
- **Decision:** what you did because of the result, such as "kept #123" or "none".

| Date | Version | Result | Decision |
| --- | --- | --- | --- |
| 2026-12-12 | `ed9dcab` | `bench --seed 0 --faults-per-type 50 --concurrency 16`, with labels and contradictions. Recall: swapped literal 46 of 50, invented claim 43 of 50, negated claim 42 of 50, blended contradiction 10 of 11. 122 of 1016 Claims flagged on the unmodified copy (12%), not checked by anyone. | None: this is the [starting point](../docs/results/README.md#the-starting-point-of-the-benchmark) for later comparisons ([#72](https://github.com/amitbaz/llm-wiki-eval/issues/72)). Most misses were lost in extraction, as on the sample, which supported the order of work already planned in [ADR 0006](../docs/adr/0006-extraction-accounts-for-every-sentence.md). Nothing was tuned on it. |
| 2026-12-12 | `4db6896` | `bench --seed 0 --faults-per-type 50 --concurrency 16 --extraction-model claude-haiku-5-5`, with labels and contradictions. Recall: swapped literal 48 of 50, invented claim 50 of 50, negated claim 49 of 50, blended contradiction 9 of 11. 171 of 1511 Claims flagged on the unmodified copy (11%), not checked by anyone. Against the starting point: 156 of 161 caught instead of 141, p = 0.031. | Kept the [new extraction](../docs/results/README.md#the-new-extraction), with Haiku ([#75](https://github.com/amitbaz/llm-wiki-eval/issues/75)). The model was chosen on the sample, before this run. Nothing was tuned on it. |

`check` and `--dry-run` call no LLM and don't count.
