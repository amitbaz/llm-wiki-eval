from pathlib import Path

from llm_wiki_eval.core import FindingsDocument, FrozenModel
from llm_wiki_eval.report.markdown import render_markdown


def write_report(document: FindingsDocument, output_dir: Path) -> None:
    write_json(document, output_dir / "findings.json")
    _replace(output_dir / "report.md", render_markdown(document))


def write_json(document: FrozenModel, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    _replace(path, document.model_dump_json(indent=2) + "\n")


def _replace(path: Path, text: str) -> None:
    # Unlink first: writing through a link could change a file in the Wiki.
    path.unlink(missing_ok=True)
    path.write_text(text, encoding="utf-8")
