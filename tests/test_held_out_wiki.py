"""The committed, frozen Held-out Wiki has only the `check` findings its README lists."""

from pathlib import Path

from llm_wiki_eval.cli import check
from llm_wiki_eval.core import DefectKind, StructuralDefect

ROOT = Path(__file__).parent.parent
HELD_OUT = ROOT / "held-out"

KNOWN_FINDINGS = {
    ("wiki/kubernetes/cleaning-up-finished-jobs.md", 21, "1.36"),
    ("wiki/kubernetes/container-lifecycle-hooks.md", 38, "1.36"),
    ("wiki/kubernetes/cronjobs.md", 18, "1.36"),
    ("wiki/kubernetes/pod-security.md", 44, "2021"),
    ("wiki/ocean/high-tide-flooding.md", 22, "2015"),
    ("wiki/rust-language/async-fn-in-traits.md", 9, "some type that behaves like this"),
}


def test_check_reports_only_the_known_findings_on_the_held_out_wiki(tmp_path: Path) -> None:
    document = check(HELD_OUT, output_dir=tmp_path / "out")

    defects = [finding for finding in document.findings if isinstance(finding, StructuralDefect)]
    assert len(defects) == len(document.findings) == len(KNOWN_FINDINGS)
    assert {(d.location.path, d.location.line, d.evidence) for d in defects} == KNOWN_FINDINGS
    assert {d.defect for d in defects} == {DefectKind.LITERAL_NOT_IN_RAW}
    assert document.articles_checked == 36


def test_every_raw_source_records_its_licence() -> None:
    raw_sources = list((HELD_OUT / "raw").rglob("*.md"))

    unlicensed = [path.name for path in raw_sources if "\n> Licence: " not in path.read_text()]

    assert len(raw_sources) == 82
    assert unlicensed == []


def test_the_held_out_wiki_shares_no_topic_with_the_sample() -> None:
    def topics(wiki: Path) -> set[str]:
        return {path.name for path in (wiki / "raw").iterdir() if path.is_dir()}

    assert topics(HELD_OUT).isdisjoint(topics(ROOT / "sample"))
