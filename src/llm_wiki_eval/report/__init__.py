"""Writes the outputs of a run. `findings.json` and `report.md` come from the same data."""

from llm_wiki_eval.report.markdown import finding_title
from llm_wiki_eval.report.writer import write_json, write_report, write_text

__all__ = ["finding_title", "write_json", "write_report", "write_text"]
