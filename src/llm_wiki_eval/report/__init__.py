"""Writes the outputs of a run. `findings.json` and `report.md` come from the same data."""

from llm_wiki_eval.report.markdown import finding_title, not_judged_line, produced_by_lines
from llm_wiki_eval.report.writer import write_json, write_report, write_text

__all__ = [
    "finding_title",
    "not_judged_line",
    "produced_by_lines",
    "write_json",
    "write_report",
    "write_text",
]
