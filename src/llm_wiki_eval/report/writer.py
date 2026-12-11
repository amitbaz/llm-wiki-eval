from pathlib import Path

from llm_wiki_eval.core import FindingsDocument
from llm_wiki_eval.report.markdown import render_markdown


def write_report(document: FindingsDocument, output_dir: Path) -> None:
    output_dir.mkdir(parents=True, exist_ok=True)
    _replace(output_dir / "findings.json", document.model_dump_json(indent=2) + "\n")
    _replace(output_dir / "report.md", render_markdown(document))


def _replace(path: Path, text: str) -> None:
    # Unlink first: writing through a link could change a file in the Wiki.
    path.unlink(missing_ok=True)
    path.write_text(text, encoding="utf-8")
