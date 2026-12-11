"""The command line around the entry points."""

from pathlib import Path

import pytest
from conftest import MakeWiki

from llm_wiki_eval.cli import main


def test_writes_reports_to_a_default_directory_in_the_current_directory(
    make_wiki: MakeWiki,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    wiki = make_wiki({"wiki/widgets/colour.md": "# Colour\n"})
    monkeypatch.chdir(tmp_path)

    status = main(["check", str(wiki)])

    assert status == 0
    assert (tmp_path / "llm-wiki-eval-report" / "findings.json").is_file()
    assert (tmp_path / "llm-wiki-eval-report" / "report.md").is_file()
    assert "1 finding" in capsys.readouterr().out


def test_output_directory_can_be_overridden(make_wiki: MakeWiki, tmp_path: Path) -> None:
    wiki = make_wiki({})

    status = main(["check", str(wiki), "--output", str(tmp_path / "elsewhere")])

    assert status == 0
    assert (tmp_path / "elsewhere" / "report.md").is_file()


def test_explains_a_wrong_wiki_path_and_exits_2(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    status = main(["check", str(tmp_path / "nowhere"), "--output", str(tmp_path / "out")])

    assert status == 2
    assert "no wiki/ directory" in capsys.readouterr().err
    assert not (tmp_path / "out").exists()


def test_explains_an_unusable_output_directory_and_exits_2(
    make_wiki: MakeWiki, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    wiki = make_wiki({})
    (tmp_path / "a-file").write_text("", encoding="utf-8")

    status = main(["check", str(wiki), "--output", str(tmp_path / "a-file")])

    assert status == 2
    assert "error: " in capsys.readouterr().err
