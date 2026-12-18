---
status: accepted
---

# Test Wikis live in a private repository

To trust the evaluator's numbers we need more test Wikis, especially Wikis whose Articles link to many Raw Sources. If they had to sit in this public repository, their Articles and Raw Sources would have to be cleared for publication, and few public Wikis fit. So every Wiki we Benchmark on, other than `sample/`, lives in the private repository `amitbaz/llm-wiki-eval-testbeds`, each with its labels, its contradictions file and its log of uses. The Held-out Wiki moved there unchanged, and its checks run in that repository's CI. `sample/` stays here, so that users can try the tool and contributors can measure a change.

Every Wiki there is a Held-out Wiki, and there may be several. Each follows the rules of [ADR 0009](0009-tune-on-the-sample-check-on-a-held-out-wiki.md): we never tune on it, never fix its individual misses, and log every use. This replaces the parts of ADR 0009 that say the Held-out Wiki is in this repository and that there is only one.

From a private Wiki we publish only the `summary.json` that `bench` writes: totals, the evaluator's commit and the Wiki's commit, with no sentence of the Wiki. The trade-off: outsiders can't rerun the Benchmark on a Held-out Wiki or check its faults, and must trust the published totals. Results already recorded in `docs/results/` stay as they are.

## Considered Options

- **Keep test Wikis public:** anyone can rerun them, but we could only use Wikis whose text may be published, and the repository would grow with test data that users don't need.
- **Keep only the Held-out Wiki public, and new Wikis private:** two sets of rules for the same kind of Wiki.
