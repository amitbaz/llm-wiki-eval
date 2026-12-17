"""The committed, frozen public sample Wiki gets no `check` findings, as its README says."""

from pathlib import Path

from fetch_sample import SAMPLE_SOURCES

from llm_wiki_eval.cli import check

SAMPLE = Path(__file__).parent.parent / "sample"


def test_check_reports_nothing_on_the_sample(tmp_path: Path) -> None:
    document = check(SAMPLE, output_dir=tmp_path / "out")

    assert document.findings == ()
    assert document.articles_checked == 33


def test_the_fetched_docs_and_only_they_are_in_the_surveyjs_topic() -> None:
    assert len(list((SAMPLE / "raw" / "surveyjs").glob("*.md"))) == len(SAMPLE_SOURCES)


def test_every_raw_source_records_its_licence() -> None:
    raw_sources = list((SAMPLE / "raw").rglob("*.md"))

    unlicensed = [path.name for path in raw_sources if "\n> Licence: " not in path.read_text()]

    assert len(raw_sources) == 58
    assert unlicensed == []
