# Reimplement upstream evidence checks instead of calling them

The `karpathy-llm-wiki` skill ships `scripts/check_evidence.py`, which already verifies verbatim literals, Raw Link integrity and unreferenced raw sources. We port its checks natively (with attribution) rather than shelling out to it, so that every structural defect uses the same finding model and report as the LLM-judged checks, and so our fault-injection benchmark can measure it alongside them. The cost is drift: upstream changes to its candidate-literal rules are not picked up automatically.

**Update, 2026-12-17:** the literal (fidelity) check was later dropped (#99). In the recorded Benchmarks it was the only Finding for 1 to 6 of 50 planted swapped literals, and it gave 6 to 9 false alarms on the Unmodified Copy, while the judge catches most swapped literals. The other checks stay.
