---
status: accepted, not built yet
---

# Planted contradictions come from a human-verified file

Deleting a `Status: Disputed` block often leaves only true statements behind, so catching 0 of 9 said little. `bench` plants faults without an LLM and can't write a one-sided statement itself. So an agent proposes statements that one linked Raw Source supports and another contradicts, with a quote for each, and a human verifies them. They start from the sample's real `Disputed` blocks and are kept in a file beside the labels. A Wiki without that file shows `n/a` for this fault type.

## Considered Options

- **Keep deleting blocks:** needs no file, but most of what it leaves behind is not a Blended Contradiction.
- **Have an LLM write them during each run:** works on any Wiki, but the faults would change from run to run, and nobody would have checked them.
