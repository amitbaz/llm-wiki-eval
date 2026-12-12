"""Claims can be extracted by another model than the one that judges them."""

import json
import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import pytest
from conftest import RAW, MakeWiki
from fakes import FakeBaseline, FakeLLM, InterruptedRunError, providers_with

from llm_wiki_eval.cli import main
from llm_wiki_eval.core import Providers

HAIKU, SONNET = "claude-haiku-5-5", "claude-sonnet-5-5"
BLUE = "Widgets are blue."
ARTICLE = f"# Alpha\n\n> Raw: [one](../raw/one.md)\n\n{BLUE}\n\nWidgets were made in 2024.\n"
EXTRACTION = "You split a wiki article into claims."
REQUOTE = "The quote below was given for a claim"


def a_wiki(make_wiki: MakeWiki, raw: str = RAW) -> Path:
    return make_wiki({"wiki/alpha.md": ARTICLE, "raw/one.md": raw})


@dataclass
class Models:
    """The LLM of each model ID a command asks for."""

    fail_after: int | None = None
    """How many calls each answers before the run is cut short."""
    asked: dict[str, FakeLLM] = field(default_factory=dict[str, FakeLLM])

    def __call__(self, model: str) -> Providers:
        llm = FakeLLM(
            name=model,
            # The second quote is not in the Article, so a verbatim one is asked for.
            claims={"# Alpha": [(BLUE, BLUE), ("Widgets are from 2024.", "from 2024")]},
            fail_after=self.fail_after,
        )
        return providers_with(self.asked.setdefault(model, llm))

    def prompts(self, model: str) -> int:
        return len(self.asked[model].prompts)


def run(models: Models, command: str, wiki: Path, out: Path, *options: str) -> None:
    status = main(
        [command, str(wiki), "-o", str(out), "--yes", *options],
        make_providers=models,
        make_baseline=lambda llm: FakeBaseline(llm=llm),
    )
    assert status == 0


def read(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


@pytest.mark.parametrize("command", ["eval", "bench"])
def test_only_extraction_uses_the_extraction_model(
    make_wiki: MakeWiki, tmp_path: Path, command: str
) -> None:
    models = Models()

    run(models, command, a_wiki(make_wiki), tmp_path / "out", "--extraction-model", SONNET)

    extracting, judging = models.asked[SONNET].prompts, models.asked[HAIKU].prompts
    articles = 1 if command == "eval" else 2
    assert sum(prompt.startswith(EXTRACTION) for prompt in extracting) == articles
    others = [prompt for prompt in extracting if not prompt.startswith(EXTRACTION)]
    assert others, "a quote that is not in the Article is asked for again"
    assert all(prompt.startswith(REQUOTE) for prompt in others)
    assert judging
    assert not any(prompt.startswith((EXTRACTION, REQUOTE)) for prompt in judging)


@pytest.mark.parametrize("command", ["eval", "bench"])
@pytest.mark.parametrize(
    ("options", "judge", "extraction"),
    [
        ((), HAIKU, HAIKU),
        (("--model", SONNET), SONNET, SONNET),
        (("--extraction-model", SONNET), HAIKU, SONNET),
        (("--model", SONNET, "--extraction-model", HAIKU), SONNET, HAIKU),
    ],
)
def test_the_output_records_both_models(
    make_wiki: MakeWiki,
    tmp_path: Path,
    command: str,
    options: tuple[str, ...],
    judge: str,
    extraction: str,
) -> None:
    models, out = Models(), tmp_path / "out"

    run(models, command, a_wiki(make_wiki), out, *options)

    assert set(models.asked) == {judge, extraction}
    results = [out / "findings.json"]
    if command == "bench":
        results = [out / "bench.json", out / "hybrid/corrupted/findings.json"]
    for document in map(read, results):
        assert (document["model"], document["extraction_model"]) == (judge, extraction)
    report = results[-1].with_name("report.md").read_text(encoding="utf-8")
    assert f"\nModel: `{judge}`\n" in report
    assert (f"\nExtraction model: `{extraction}`\n" in report) == (judge != extraction)


def test_each_models_calls_are_recorded_at_its_own_price(
    make_wiki: MakeWiki, tmp_path: Path
) -> None:
    models, out = Models(), tmp_path / "out"

    run(models, "eval", a_wiki(make_wiki), out, "--extraction-model", SONNET)

    def tokens(model: str) -> tuple[int, int, int, int]:
        calls = models.asked[model].every_call
        return (
            sum(c.input_tokens - c.cache_write_tokens - c.cache_read_tokens for c in calls),
            sum(c.cache_write_tokens for c in calls),
            sum(c.cache_read_tokens for c in calls),
            sum(c.output_tokens for c in calls),
        )

    plain, _, _, extracted = tokens(SONNET)
    uncached, written, read_back, judged = tokens(HAIKU)
    assert read_back > 0
    dollars = (
        (plain * 2 + extracted * 10)
        + (uncached * 0.10 + written * 0.125 + read_back * 0.01 + judged * 0.50)
    ) / 1_000_000
    usage = read(out / "findings.json")["usage"]
    assert usage["cost_usd"] == pytest.approx(dollars)
    assert usage["llm_calls"] == models.prompts(SONNET) + models.prompts(HAIKU)


def estimated_dollars(
    wiki: Path, capsys: pytest.CaptureFixture[str], command: str, *options: str
) -> float:
    status = main([command, str(wiki), "--dry-run", *options], make_providers=Models())
    assert status == 0
    [cost] = re.findall(r"Cost: +about \$([\d.]+)", capsys.readouterr().out)
    return float(cost)


@pytest.mark.parametrize("command", ["eval", "bench"])
def test_the_estimate_prices_each_models_calls(
    make_wiki: MakeWiki, capsys: pytest.CaptureFixture[str], command: str
) -> None:
    """Judging is priced with one model in both runs of a pair, so only extraction differs."""
    sentences = "\n\n".join(f"Widget {n} is blue." for n in range(600))
    raw = "# One\n\n" + "Widgets are blue and round. " * 300
    wiki = make_wiki(
        {
            "wiki/alpha.md": f"# Alpha\n\n> Raw: [one](../raw/one.md)\n\n{sentences}\n",
            "raw/one.md": raw,
        }
    )

    def dollars(judge: str, extraction: str) -> float:
        options = ("--model", judge, "--extraction-model", extraction)
        return estimated_dollars(wiki, capsys, command, *options)

    both_haiku, both_sonnet = dollars(HAIKU, HAIKU), dollars(SONNET, SONNET)
    extracting, judging = dollars(HAIKU, SONNET), dollars(SONNET, HAIKU)
    assert both_haiku < extracting < judging < both_sonnet
    assert extracting + judging == pytest.approx(both_haiku + both_sonnet, abs=0.03)


def test_the_estimate_names_both_models_and_one_without_a_price(
    make_wiki: MakeWiki, capsys: pytest.CaptureFixture[str]
) -> None:
    wiki = a_wiki(make_wiki)

    main(
        ["eval", str(wiki), "--dry-run", "--extraction-model", "claude-other"],
        make_providers=Models(),
    )

    out = capsys.readouterr().out
    assert f"Estimate for {HAIKU}, extracting with claude-other (" in out
    assert "unknown: no price on record for claude-other\n" in out


def test_compare_names_both_models(
    make_wiki: MakeWiki, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    wiki = a_wiki(make_wiki)
    run(Models(), "bench", wiki, tmp_path / "before")
    run(Models(), "bench", wiki, tmp_path / "after", "--extraction-model", SONNET)
    before, after = tmp_path / "before/bench.json", tmp_path / "after/bench.json"
    capsys.readouterr()

    assert main(["compare", str(before), str(after)]) == 0

    out = capsys.readouterr().out
    assert f"Before: {before} ({HAIKU})\n" in out
    assert f"After:  {after} ({HAIKU}, extracting with {SONNET})\n" in out


def test_does_not_resume_from_a_run_with_another_extraction_model(
    make_wiki: MakeWiki, tmp_path: Path
) -> None:
    wiki, out = a_wiki(make_wiki), tmp_path / "out"
    with pytest.raises(InterruptedRunError):
        run(Models(fail_after=3), "eval", wiki, out)

    other = Models()
    run(other, "eval", wiki, out, "--extraction-model", SONNET)
    same = Models()
    run(same, "eval", wiki, out)

    assert (other.prompts(SONNET), other.prompts(HAIKU)) == (2, 2)
    assert same.prompts(HAIKU) == 1, "resumes after the extraction and the first Claim"


def test_labels_judge_takes_no_extraction_model(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    argv = ["labels", "judge", str(tmp_path), "labels.json", "--extraction-model", SONNET]
    with pytest.raises(SystemExit):
        main(argv)
    assert "--extraction-model" in capsys.readouterr().err
