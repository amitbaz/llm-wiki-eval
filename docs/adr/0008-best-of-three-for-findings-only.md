---
status: proposed, postponed
---

# Best of 3 judgments, for Findings only

Postponed until the Benchmark can measure its effect. The closest published study gained only 1 to 3 points ([research](../research/evaluating-the-evaluator.md)).

An LLM judge can answer the same question differently each time, so some Findings appear in one run and not in the next. A Claim that would become a Finding is judged twice more, and reported when at least 2 of the 3 results are a Finding. The report shows the vote. A Claim that is Supported the first time is not judged again.

## Considered Options

- **Judge every Claim 3 times:** this would also catch random misses by the judge, but costs about $0.60 for the sample in judging alone, over the limit in [ADR 0007](0007-extraction-model-separate-from-judge.md). In the recorded `hybrid` benchmark the judge lost none of the missed faults, though that is one run.
- **Judge a Finding twice and require both to agree:** cheaper still, but one wrong answer would drop a real mistake.

## Consequences

- Voting removes random errors only. A Claim the judge misreads every time is still reported. One false alarm is in all 5 recorded outputs.
- It can also drop a real mistake, and it can only raise a Faithfulness Score, because Supported Claims are not judged again.
- Running the same `eval` 5 times afterwards shows how much Findings still change.
