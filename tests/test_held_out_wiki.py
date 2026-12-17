"""The committed, frozen Held-out Wiki gets no `check` findings, as its README says."""

from pathlib import Path

from llm_wiki_eval.cli import check

ROOT = Path(__file__).parent.parent
HELD_OUT = ROOT / "held-out"


def test_check_reports_nothing_on_the_held_out_wiki(tmp_path: Path) -> None:
    document = check(HELD_OUT, output_dir=tmp_path / "out")

    assert document.findings == ()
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
