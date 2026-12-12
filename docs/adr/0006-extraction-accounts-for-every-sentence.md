---
status: accepted, the check for lost details not built yet
---

# Extraction accounts for every sentence

The judge sees only a Claim's text, so a mistake that extraction skips or leaves out can't be caught later. In the recorded `hybrid` benchmark all 9 missed false statements were lost this way: 2 sentences were skipped, and 7 Claims left out the wrong detail. So our code splits the Article into numbered sentences, and the LLM must return Claims for each number or say there is nothing to check. It is asked once more for any it left out, and the report lists what is still unchecked. Code also checks, without an LLM, that every number, inline code and negation in a sentence reaches one of its Claims. Claimify, a published method, records an outcome per sentence in the same way ([research](../research/evaluating-the-evaluator.md)).

## Considered Options

- **Only reword the prompt** to keep every detail: cheaper, but nothing would show when a sentence is skipped. We reword it as well.
- **Judge whole sentences without extraction:** nothing can be skipped, but one sentence can hold several facts that need different Verdicts.
- **Use an existing extractor:** none we found gives quotes, line numbers, visible skips and Comparative Claims together.

## Consequences

- Skipped sentences become visible, and so do lost numbers, inline code and negations. Other lost details, such as a condition, do not.
- The 9 misses are from one run. `full-context` mode, which extracted again, caught 4 of them, so some losses may be chance.
