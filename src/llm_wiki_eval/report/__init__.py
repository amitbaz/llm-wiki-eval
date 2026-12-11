"""Writes the outputs of a run. `findings.json` and `report.md` come from the same data."""

from llm_wiki_eval.report.writer import write_json, write_report

__all__ = ["write_json", "write_report"]
