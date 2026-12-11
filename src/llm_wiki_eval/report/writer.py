from pathlib import Path

from llm_wiki_eval.core import FindingsDocument
from llm_wiki_eval.report.markdown import render_markdown


def write_report(document: FindingsDocument, output_dir: Path) -> None:
    output_dir.mkdir(parents=True, exist_ok=True)
    (output_dir / "findings.json").write_text(
        document.model_dump_json(indent=2) + "\n", encoding="utf-8"
    )
    (output_dir / "report.md").write_text(render_markdown(document), encoding="utf-8")
