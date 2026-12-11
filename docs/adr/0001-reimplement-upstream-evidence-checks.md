# Reimplement upstream evidence checks instead of calling them

The `karpathy-llm-wiki` skill ships `scripts/check_evidence.py`, which already verifies verbatim literals, Raw-link integrity and unreferenced raw sources. We port its checks natively (with attribution) rather than shelling out to it, so that every structural defect flows through the same finding model and report as the LLM-judged checks, and so our fault-injection benchmark can measure it alongside them. The cost is drift: upstream changes to its candidate-literal rules are not picked up automatically.
