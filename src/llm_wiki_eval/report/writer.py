from pathlib import Path

from llm_wiki_eval.core import FindingsDocument, FrozenModel
from llm_wiki_eval.report.markdown import render_markdown


def write_report(document: FindingsDocument, output_dir: Path) -> None:
    write_json(document, output_dir / "findings.json")
    write_text(render_markdown(document), output_dir / "report.md")


def write_json(document: FrozenModel, path: Path) -> None:
    write_text(document.model_dump_json(indent=2) + "\n", path)


def write_text(text: str, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    # Unlink first: writing through a link could change a file in the Wiki.
    path.unlink(missing_ok=True)
    path.write_text(text, encoding="utf-8")
