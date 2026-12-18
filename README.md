<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/brand/horizontal-animated-dark.svg">
    <img src="docs/brand/horizontal-animated.svg" alt="llm-wiki-eval logo" width="480">
  </picture>
</p>

<p align="center">
  <a href="https://github.com/amitbaz/llm-wiki-eval/actions/workflows/ci.yml"><img src="https://github.com/amitbaz/llm-wiki-eval/actions/workflows/ci.yml/badge.svg?branch=main" alt="CI status"></a>
  <a href="https://github.com/amitbaz/llm-wiki-eval/releases/latest"><img src="https://img.shields.io/github/v/release/amitbaz/llm-wiki-eval" alt="Latest release"></a>
  <a href="pyproject.toml"><img src="https://img.shields.io/badge/python-3.12%2B-blue?logo=python&logoColor=white" alt="Python 3.12 or later"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-green" alt="MIT license"></a>
</p>

<p align="center">
  Created and built by <a href="https://github.com/amitbaz">Amit Baz</a>
</p>

# llm-wiki-eval

Checks every statement of an LLM wiki against its sources, with evidence, and publishes how often it is
wrong. Most wikis' lint steps only compare pages with each other.

`llm-wiki-eval` is a Python command-line tool for wikis compiled by a large language model (LLM) from raw
sources, following [Karpathy's LLM Wiki idea](https://gist.github.com/karpathy/442a6bf555914893e9891c11519de94f).
It never writes to the wiki. The tool reports:

- Broken links to sources
- Numbers and quotes that the sources don't contain
- Claims that the sources contradict or don't support

## How it differs from your wiki's lint step

Karpathy's lint step, and that of most LLM wiki tools, looks for problems between pages and in links. It
doesn't check each claim against the source it came from. We read the lint code of the 7 most-starred LLM
wiki tools on GitHub in December 2026:

- 3 of the 7 read the text of the sources: one matches numbers, dates and quotes word for word, one has the
  agent spot-check a sample, and one has a separate `eval` command that judges a sample of cited paragraphs.
- Where they judge meaning, the judge is by default the LLM or agent that wrote the wiki.
- We found none that publishes how often its lint misses a mistake or raises a false alarm.

`llm-wiki-eval` judges each claim it extracts against each source that its article links to. The judge is
a model you pick, so it can differ from the one that wrote the wiki. It tells unsupported claims from
contradicted ones, finds sources that disagree, and publishes how many planted mistakes it misses, in the
next section. How often its findings are false alarms on real wikis isn't known yet.
[How LLM Wiki tools lint](docs/research/how-llm-wiki-tools-lint.md) has the details and links to the code
we read.

## What it does well, and its limits

**It finds 96–97% of the mistakes we plant in two test wikis, and shows the source text behind each
finding about a claim.** Use it to find what needs a second look: read the evidence before you change an
article, and don't take a clean report as proof that there are no mistakes.

**[Not reliable yet for articles that link to many sources](docs/strengths-and-limits.md#articles-that-link-to-many-sources).**

| Works well today | Known limits |
| --- | --- |
| Invented sentences: it caught all 100 that we planted | Real mistakes are probably harder to find than planted ones |
| Real LLM mistakes in news and web texts: the judge (the LLM that checks each claim), tested alone, caught 85 of 100, and passed 84 of 100 sentences with no marked mistake | It flags about 1 in 10 statements in the unmodified test wikis. These are unchecked, so the share that is right isn't known |
| Broken source links, and numbers and quotes missing from the sources: found for free, without an LLM | Sources that disagree: it found 7 of 9 planted cases in one test wiki and 9 of 11 in the other, a small sample |
| Gaps in the check: the report lists the articles and claims that it could not judge | It doesn't detect what an article leaves out, a skipped table row or a lost condition |
| Cost: $0.03 to $0.04 per article in the test wikis, with the default model | Not tested: other languages, other models as judge, private wikis and large wikis |

We recorded these numbers while developing release 0.2.0. The numbers on planted mistakes come from
commit `4db6896`. [Recorded results](docs/results/README.md) describes each run.
[Strengths and limits](docs/strengths-and-limits.md) has the evidence, and what to check by hand.

## Install

You need [uv](https://docs.astral.sh/uv/) and Python 3.12 or later. Install the latest release, without
cloning the repository:

```sh
uv tool install git+https://github.com/amitbaz/llm-wiki-eval@v0.2.0
```

Clone the repository instead if you want to try the sample wiki, follow the guides or change the code:

```sh
git clone https://github.com/amitbaz/llm-wiki-eval.git
cd llm-wiki-eval
uv sync
```

In a clone, put `uv run` before each command, as the guides do: `uv run llm-wiki-eval`.

## Check a wiki

Point `check` at a folder with two subfolders: `raw/` for your Raw Sources, the original documents,
and `wiki/` for your Articles, the pages the LLM wrote from them. `check` is free and calls no LLM:

```sh
llm-wiki-eval check path/to/wiki-project
```

The report lists each problem with its file and line:

```markdown
### wiki/surveyjs/storing-survey-results.md

- **Structural Defect: broken Raw Link** (line 4): `../../raw/surveyjs/store-survey-results-v1.md` points to no existing Raw Source.
```

A Claim is a single factual statement in an Article. To judge every Claim against its Raw Sources, use
`eval`. It calls the Anthropic API, so you need an
[Anthropic API key](https://platform.claude.com/) and each run costs money: $0.98 for the
33 Articles of the sample wiki in the last recorded run. It prints an estimate ($1.05 for those Articles)
and asks before it starts.

```sh
export ANTHROPIC_API_KEY=your_api_key_here
llm-wiki-eval eval path/to/wiki-project
```

<p align="center">
  <img src="docs/images/eval.gif" alt="llm-wiki-eval judging the sample wiki: it shows an estimate, asks before it starts, follows each Article, then lists the Faithfulness Scores" width="600">
</p>

Both commands write `report.md` and `findings.json` to `./llm-wiki-eval-report/`.

## Find the right guide

Each guide covers one task or topic:

| To do this | Read |
| --- | --- |
| Try the tool on a sample wiki and learn to read its report | [Getting started](docs/getting-started.md) |
| See what the tool does well, its limits, and what to check by hand | [Strengths and limits](docs/strengths-and-limits.md) |
| See how well the evaluator does on the sample wiki, and the judge on real LLM mistakes | [Recorded results](docs/results/README.md) |
| Limit what an `eval` costs, or resume one | [Control the cost of an eval](docs/how-to/control-eval-cost.md) |
| Measure how many faults the evaluator catches | [Benchmark the evaluator](docs/how-to/benchmark.md) |
| Build a set of human-verified Claims | [Label Claims](docs/how-to/label-claims.md) |
| Look up a command, option, Finding or output file | [Reference](docs/reference.md) |
| Understand how Claims are judged and scored | [How it works](docs/how-it-works.md) |

Design decisions are in the [architecture decision records (ADRs)](docs/adr). The
[sample wiki README](sample/README.md) describes the sample wiki. We also measure the tool on a
Held-out Wiki, which we never tune it on, so it shows whether an improvement also holds on other wikis.
Test wikis like it are kept in a private repository, so that we can use wikis whose text we may not
publish. We publish only their totals, so you can't rerun those numbers yourself; see
[ADR 0011](docs/adr/0011-test-wikis-live-in-a-private-repository.md).

## Author and credits

`llm-wiki-eval` is designed, built and maintained by [Amit Baz](https://github.com/amitbaz).

The deterministic checks are a native port of `scripts/check_evidence.py` from
[Astro-Han/karpathy-llm-wiki](https://github.com/Astro-Han/karpathy-llm-wiki) (MIT, Copyright (c)
2026 Yuhan Lei). The check for index drift, where the wiki's index no longer matches its Articles,
follows that skill's lint rules. See
[ADR 0001](docs/adr/0001-reimplement-upstream-evidence-checks.md). A parity test runs the upstream
script, kept in [tests/upstream](tests/upstream), on a shared fixture Wiki.

## Contribute

[CONTRIBUTING.md](CONTRIBUTING.md) covers running the checks, opening a pull request and releasing a
version. [CHANGELOG.md](CHANGELOG.md) lists what changed in each version.

## License

[MIT](LICENSE)

Star ⭐ if it helps you trust your wiki.
