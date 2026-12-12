# Uses of the Held-out Wiki

Every run of `eval` or `bench` on this Wiki, oldest first, including runs that failed or showed no
change. [The rules](../CONTRIBUTING.md#use-the-held-out-wiki) explain why.

- **Date:** the day of the run, as YYYY-MM-DD.
- **Version:** the commit of the evaluator, and the models if they were not the defaults.
- **Result:** the command's options, recall for each type of Planted Fault, and false alarms.
- **Decision:** what you did because of the result, such as "kept #123" or "none".

| Date | Version | Result | Decision |
| --- | --- | --- | --- |

No uses yet. `check` and `--dry-run` call no LLM and don't count.
