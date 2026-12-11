# DeepEval as the claim judge, via its private verdict hooks

We judge claims with DeepEval's `FaithfulnessMetric` because it is the only candidate with a native three-way verdict (supported / contradicted / not backed up), which blended-contradiction detection depends on. We drive it through private members (`claims`, `truths`, `_generate_verdicts`) so we can supply our own claims and raw passages and skip its lossy "truths extraction" step. That coupling is contained in the `judge/` adapter, the DeepEval version is pinned, and a contract test fails loudly if an upgrade breaks the hooks.

## Considered Options

- **DeepEval public API, one test case per claim** — fully supported, but ~3 LLM calls per claim and truths extraction still runs.
- **Ragas Faithfulness + our own contradiction prompt** — clean public API for custom claims, but binary verdicts only and a 452 MB LangChain-heavy install. Kept as an optional benchmark baseline (`[baselines]` extra) instead.
