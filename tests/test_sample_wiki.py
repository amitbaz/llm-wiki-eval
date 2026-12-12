"""The committed, frozen public sample Wiki has only the `check` findings its README lists."""

from pathlib import Path

from fetch_sample import SAMPLE_SOURCES

from llm_wiki_eval.cli import check
from llm_wiki_eval.core import DefectKind, StructuralDefect

SAMPLE = Path(__file__).parent.parent / "sample"


KNOWN_FINDINGS = {
    ("wiki/earthquakes/what-causes-earthquakes.md", 27, "2004 M"),
    ("wiki/earthquakes/what-causes-earthquakes.md", 27, "2011 M"),
    ("wiki/monetary-policy/federal-funds-rate-decisions.md", 15, "2024-09-18"),
    ("wiki/monetary-policy/federal-funds-rate-decisions.md", 16, "2024-11-07"),
    ("wiki/monetary-policy/federal-funds-rate-decisions.md", 17, "2024-12-18"),
    ("wiki/monetary-policy/federal-funds-rate-decisions.md", 18, "2025-12-10"),
    (
        "wiki/monetary-policy/federal-funds-rate-decisions.md",
        36,
        "in considering additional adjustments",
    ),
    (
        "wiki/monetary-policy/federal-funds-rate-decisions.md",
        36,
        "in considering the extent and timing of additional adjustments",
    ),
    ("wiki/monetary-policy/inflation-in-2024.md", 29, "2022"),
}


def test_check_reports_only_the_known_findings_on_the_sample(tmp_path: Path) -> None:
    document = check(SAMPLE, output_dir=tmp_path / "out")

    defects = [finding for finding in document.findings if isinstance(finding, StructuralDefect)]
    assert len(defects) == len(document.findings) == len(KNOWN_FINDINGS)
    assert {(d.location.path, d.location.line, d.evidence) for d in defects} == KNOWN_FINDINGS
    assert {d.defect for d in defects} == {DefectKind.LITERAL_NOT_IN_RAW}
    assert document.articles_checked == 33


def test_the_fetched_docs_and_only_they_are_in_the_surveyjs_topic() -> None:
    assert len(list((SAMPLE / "raw" / "surveyjs").glob("*.md"))) == len(SAMPLE_SOURCES)


def test_every_raw_source_records_its_licence() -> None:
    raw_sources = list((SAMPLE / "raw").rglob("*.md"))

    unlicensed = [path.name for path in raw_sources if "\n> Licence: " not in path.read_text()]

    assert len(raw_sources) == 58
    assert unlicensed == []
