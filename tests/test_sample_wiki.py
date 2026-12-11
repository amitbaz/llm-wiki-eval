"""The committed, frozen public sample Wiki passes `check`."""

from pathlib import Path

from fetch_sample import SAMPLE_SOURCES

from llm_wiki_eval.cli import check

SAMPLE = Path(__file__).parent.parent / "sample"


def test_the_compiled_sample_wiki_has_no_structural_defects(tmp_path: Path) -> None:
    document = check(SAMPLE, output_dir=tmp_path / "out")

    assert document.findings == ()
    assert document.articles_checked == 6
    assert len(list((SAMPLE / "raw").rglob("*.md"))) == len(SAMPLE_SOURCES)
