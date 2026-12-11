"""The committed public sample Wiki passes `check`."""

from pathlib import Path

from fetch_sample import SAMPLE_SOURCES

from llm_wiki_eval.cli import check

SAMPLE = Path(__file__).parent.parent / "sample"


def test_the_sample_wiki_has_no_defects_beyond_raw_sources_not_yet_compiled(
    tmp_path: Path,
) -> None:
    document = check(SAMPLE, output_dir=tmp_path / "out")

    assert {finding.defect for finding in document.findings} <= {"unreferenced_raw_source"}
    assert len(list((SAMPLE / "raw").rglob("*.md"))) == len(SAMPLE_SOURCES)
