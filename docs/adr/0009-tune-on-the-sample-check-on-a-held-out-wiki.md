---
status: accepted, partly replaced by 0011
---

# Tune on the sample, check on a Held-out Wiki

[ADR 0011](0011-test-wikis-live-in-a-private-repository.md) moves the Held-out Wiki to a private repository and allows several, each under these rules.

Adjusting prompts until the sample's Planted Faults are caught can raise the score without making the evaluator better on other Wikis. So we tune only on the public sample, and check each finished change on one Held-out Wiki in this repo, about different topics. Each has about 30 Articles, so the sample grew from 6 to 33. Both cover several topics and kinds of sources, including transcripts. We don't write fixes for the Held-out Wiki's individual misses, or it would become a second sample to tune on. Accepting or rejecting changes by its result is also mild tuning, so every use is logged. It is a warning light, not proof.

Size comes from Articles, not from more faults in the same ones, because faults in one Article tend to be caught or missed together. In a [simulation](../research/evaluating-the-evaluator.md#how-many-articles-we-need), a gain of 20 points in recall was noticed 5% of the time with 6 Articles and 30 faults, 28% with 6 and 150, and 98% with 30 and 150.

## Considered Options

- **Held-back seeds alone:** they plant different faults, but in the same Articles.
- **About 100 Articles each:** more certain, but a before and after `bench` would take about $14 and 14 hours.
- **Several Held-out Wikis:** stronger evidence, but a human has to verify labels for each. If 30 Articles turn out to be too few, we add Articles to these two Wikis. We replace the Held-out Wiki only once it has been used for tuning.
