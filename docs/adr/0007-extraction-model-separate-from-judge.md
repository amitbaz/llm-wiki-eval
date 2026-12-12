---
status: accepted, built and measured; the default stays Haiku
---

# The extraction model can differ from the judge model

Accuracy matters more than cost, as long as `eval` costs at most $0.07 per Article, or about $0.40 for the 6-Article sample. The recorded run of that sample cost $0.21, of which extraction was an estimated $0.01 to $0.02: it makes 6 of 414 calls, while judging reads Raw Source text for every Claim. A stronger model is therefore worth testing for extraction, where the recorded misses happened, but is not affordable for judging. Haiku keeps judging. Haiku and Sonnet are compared for extraction, and the default is the one that misses fewer Planted Faults within the limit, if the difference is larger than chance; otherwise it stays Haiku.

## Result

Sonnet did not pass the rule, so Haiku stays the default for extraction. On the sample, one run each, Haiku caught 152 of 159 Planted Faults and Sonnet 155. That is not larger than chance (p = 0.375). `eval` cost $0.030 per Article with Haiku and $0.058 with Sonnet, so both are within the limit. On the Held-out Wiki, Haiku caught 156 of 161, up from 141 (p = 0.031), for $0.040 per Article.

This doesn't show that the two are equally good: with 7 misses left, Sonnet had almost no room to pass the test. Sonnet ran before a fix for cut-off answers and Haiku after it, but none of Sonnet's answers were cut off ([results](../results/README.md#the-first-haiku-run-and-the-cut-off-fix)). `--extraction-model` selects Sonnet for those who want it.

## Considered Options

- **Sonnet for both:** about $4.17 for the 6-Article sample by the same estimate, 20 times the cost of the recorded run.
- **Haiku for both, always:** cheapest, and the result above. Before the runs, Sonnet for extraction was estimated to bring the recorded run to $0.40 to $0.65, so it would fit the limit only if judging got cheaper. It did, with prompt caching.
