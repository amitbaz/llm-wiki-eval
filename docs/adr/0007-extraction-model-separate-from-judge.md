---
status: accepted, not built yet
---

# The extraction model can differ from the judge model

Accuracy matters more than cost, as long as `eval` costs at most $0.07 per Article, or about $0.40 for the 6-Article sample. The recorded run of that sample cost $0.21, of which extraction was an estimated $0.01 to $0.02: it makes 6 of 414 calls, while judging reads Raw Source text for every Claim. A stronger model is therefore worth testing for extraction, where the recorded misses happened, but is not affordable for judging. Haiku keeps judging. Haiku and Sonnet are compared for extraction, and the default is the one that misses fewer Planted Faults within the limit, if the difference is larger than chance; otherwise it stays Haiku.

## Considered Options

- **Sonnet for both:** about $4.17 for the 6-Article sample by the same estimate, 20 times today's cost.
- **Haiku for both, always:** cheapest, and still the result if Sonnet does not miss fewer faults. Sonnet for extraction would bring today's run to an estimated $0.40 to $0.65, so it only fits the limit if judging gets cheaper, for example with prompt caching.
