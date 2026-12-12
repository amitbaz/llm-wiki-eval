"""The command line around the entry points."""

from importlib.metadata import version
from pathlib import Path

import pytest
from conftest import RAW, MakeWiki
from fakes import NOT_FOUND, FakeLLM, providers_with

from llm_wiki_eval.cli import main
from llm_wiki_eval.core import Providers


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


def test_raw_and_wiki_folder_names_can_be_overridden(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    wiki = tmp_path / "my-wiki"
    (wiki / "pages").mkdir(parents=True)
    (wiki / "sources").mkdir()
    (wiki / "sources/here.md").write_text("# Here\n", encoding="utf-8")
    (wiki / "pages/colour.md").write_text("# Colour\n\nSee [[here]].\n", encoding="utf-8")
    out = tmp_path / "out"

    status = main(
        ["check", str(wiki), "--wiki-dir", "pages", "--raw-dir", "sources", "--output", str(out)]
    )

    assert status == 0
    assert "0 findings" in capsys.readouterr().out


def test_eval_judges_with_claude_haiku_unless_told_otherwise(
    make_wiki: MakeWiki, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    wiki = make_wiki({"wiki/widgets/colour.md": "# Colour\n\nSee [[here]].\n", "raw/here.md": RAW})
    models: list[str] = []

    def providers(model: str) -> Providers:
        models.append(model)
        return providers_with(FakeLLM(name=model))

    default = main(
        ["eval", str(wiki), "-o", str(tmp_path / "a"), "--yes"], make_providers=providers
    )
    chosen = main(
        ["eval", str(wiki), "-o", str(tmp_path / "b"), "--model", "claude-other", "--yes"],
        make_providers=providers,
    )

    assert (default, chosen) == (0, 0)
    assert models == ["claude-haiku-5-5", "claude-other"]
    assert "0 findings" in capsys.readouterr().out


def test_eval_reports_progress_per_article_on_stderr(
    make_wiki: MakeWiki, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    linked = "# {title}\n\n> Raw: [w](../raw/here.md)\n\nWidgets are blue.\n"
    wiki = make_wiki(
        {
            "wiki/a.md": linked.format(title="Alpha"),
            "wiki/b.md": linked.format(title="Beta"),
            "wiki/unlinked.md": "# Gamma\n\nNo sources.\n",
            "raw/here.md": RAW,
        }
    )
    llm = FakeLLM(
        claims={
            "# Alpha": [("Widgets are blue.", "Widgets are blue.")],
            "# Beta": [
                ("Widgets are blue.", "Widgets are blue."),
                ("Widgets are big.", "Widgets are blue."),
            ],
        },
        verdicts={("Widgets are big.", "Widgets are blue."): (NOT_FOUND, "Size not covered.")},
    )

    main(
        ["eval", str(wiki), "-o", str(tmp_path / "out"), "--yes", "--concurrency", "1"],
        make_providers=lambda _: providers_with(llm),
    )

    assert capsys.readouterr().err.splitlines()[2:] == [
        "[1/2] wiki/a.md",
        "      1 Claim, 0 Findings, Faithfulness Score 100%",
        "[2/2] wiki/b.md",
        "      2 Claims, 1 Finding, Faithfulness Score 50%",
    ]


def test_version_is_printed_without_a_command(capsys: pytest.CaptureFixture[str]) -> None:
    with pytest.raises(SystemExit) as stopped:
        main(["--version"])

    assert stopped.value.code == 0
    assert capsys.readouterr().out == f"llm-wiki-eval {version('llm-wiki-eval')}\n"
