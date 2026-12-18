# Contributing to llm-wiki-eval

Report bugs and suggest changes in
[GitHub Issues](https://github.com/amitbaz/llm-wiki-eval/issues). For anything larger than a small
fix, open an issue before you write code, so we can agree on the approach.

## Run the checks locally

You need [uv](https://docs.astral.sh/uv/) and Python 3.12 or later. Install the dependencies, then
run the linters, type checker and tests:

```sh
uv sync
uv run ruff check && uv run ruff format --check
uv run pyright
uv run lint-imports
uv run pytest
```

The tests need no API key.

Continuous integration (CI) runs without the `baselines` extra, which skips
`tests/test_ragas_contract.py`. After changing the Ragas version or `bench/ragas.py`, run the tests
with it: `uv run --extra baselines pytest`.

## Open a pull request

`main` is protected: every change goes through a pull request, and the `checks` job must pass.

To open one:

1. Create a branch from `main`.
2. Make one logical change, with tests for any change in behavior.
3. Start each commit subject with a verb, such as "Add", "Fix" or "Remove", and end it with the issue
   number if there is one: `Report Misattributed Claims (#11)`.
4. If users will notice the change, add a line under `## Unreleased` in
   [CHANGELOG.md](CHANGELOG.md), below one of these headings: `### Added`, `### Changed`, `### Fixed`
   or `### Removed`. Start a breaking change with "**Breaking:**" and say what users must do.
   The `changelog` job fails without a change to this file. If users won't notice your change, ask a
   maintainer to add the `skip-changelog` label.

Use the terms in [GLOSSARY.md](GLOSSARY.md) in code and docs. Record decisions that are hard to
reverse in [docs/adr/](docs/adr).

## Measure a change with a paid run

A `bench` run costs dollars and its result is recorded, so find problems before you start it:

1. **Review the code first**, and fix what the review finds. A bug in scoring or resuming that is found
   later means scoring the finished runs again, or paying for new ones.
2. **Run `eval` on the longest Article of the sample**, with the models and options you will measure. It
   costs about $0.10, and long Articles are the first to hit the limit on the length of an LLM answer:

   ```sh
   wc -c sample/wiki/*/*.md | sort -n | tail -2
   uv run llm-wiki-eval eval sample --articles 'wiki/surveyjs/expressions.md'
   ```

   Go on only if the report lists no Article or Claim as not judged.
3. **Run `bench sample`** with the same models and options.

## Use the Held-out Wiki

We tune the evaluator on the [sample](sample/README.md), and check finished changes on a Held-out Wiki.
The Held-out Wikis, with their labels and their logs of uses, are in the private repository
`amitbaz/llm-wiki-eval-testbeds`, because their text may not be published here: see
[ADR 0011](docs/adr/0011-test-wikis-live-in-a-private-repository.md). A Held-out Wiki shows whether an
improvement holds on other Wikis only as long as nobody tunes on it, so for each one:

1. **Never tune on it.** Adjust prompts, models and settings on the sample. Run the Held-out Wiki once
   the change is finished.
2. **Never fix its individual misses.** Don't write a fix for a Planted Fault it missed or a false alarm
   it raised, and don't correct its Articles. Look for the same weakness in the sample instead.
3. **Log every use** in the `USES.md` beside the Wiki in the private repository: the date, the version,
   the result and the decision. Include runs that failed or changed nothing.

A good result is a warning light that stayed off, not proof. Keeping or dropping changes by this result
is also mild tuning, which is why the log matters. See
[ADR 0009](docs/adr/0009-tune-on-the-sample-check-on-a-held-out-wiki.md).

`check` and `bench --dry-run` call no LLM, so you may run them at any time without logging them.

## Release a version

Maintainers only. Versions follow [Semantic Versioning](https://semver.org). The public interface is
the commands, their options and exit codes, and the output files. Until 1.0.0, use:

- **minor** for new features and breaking changes
- **patch** for everything else

Release from an up-to-date `main`. Replace `X.Y.Z` with the new version.

1. Create the branch `release-X.Y.Z`.
2. Run `uv version X.Y.Z`, which updates `pyproject.toml` and `uv.lock`.
3. If extraction, search or judging changed since the last release, measure the evaluator again, as
   [below](#measure-a-release).
4. In `CHANGELOG.md`, rename `## Unreleased` to `## X.Y.Z - YYYY-MM-DD`, and add an empty
   `## Unreleased` above it. Update the version in the README's install command. Make the notes in
   the README and `docs/strengths-and-limits.md` say which release and which commit their numbers
   describe. If you didn't measure again, that is still the older commit.
5. Open a pull request and merge it once `checks` passes.
6. Save the new changelog section to a file outside the repository, such as `/tmp/notes.md`. Then tag
   the merged commit and publish the release:

   ```sh
   git switch main && git pull --ff-only
   git tag -a vX.Y.Z -m "vX.Y.Z"
   git push origin vX.Y.Z
   gh release create vX.Y.Z --verify-tag --title "vX.Y.Z" --notes-file /tmp/notes.md
   ```

Never move or reuse a published tag. If a release is broken, publish a new patch version.

### Measure a release

The published numbers must describe the code that users install. Measuring everything costs about $5:

| What | Cost | When |
| --- | --- | --- |
| `bench` on the sample | $2.10 | Every time |
| RAGTruth, which tests the judge on real mistakes | $0.06 | If judging changed |
| `bench` on the Held-out Wiki | $3.02 | For a large change only: each use wears it out |

1. Commit the new version number first, so that the reports name the release. Then do steps 1 and 2 of
   [Measure a change with a paid run](#measure-a-change-with-a-paid-run).
2. Run what the table asks for. Build `ragtruth/selection.json` first, as
   [its README](ragtruth/README.md) says:

   ```sh
   uv run llm-wiki-eval bench sample --seed 0 --faults-per-type 50 --concurrency 16 --labels sample/labels.json --contradictions sample/contradictions.json --output release-sample
   uv run llm-wiki-eval labels judge --ragtruth ragtruth/selection.json --output release-ragtruth
   ```

   For the Held-out Wiki, clone the private repository beside this one, with no uncommitted changes, and
   run `bench` on it from here:

   ```sh
   git clone git@github.com:amitbaz/llm-wiki-eval-testbeds.git ../llm-wiki-eval-testbeds
   uv run llm-wiki-eval bench ../llm-wiki-eval-testbeds/held-out --seed 0 --faults-per-type 50 --concurrency 16 --labels ../llm-wiki-eval-testbeds/held-out/labels.json --contradictions ../llm-wiki-eval-testbeds/held-out/contradictions.json --output release-held-out
   ```

3. Log a Held-out run in the `USES.md` beside the Wiki in the private repository, as
   [its rules](#use-the-held-out-wiki) say.
4. Record the results in [docs/results/](docs/results/README.md) with the commit you measured, and
   update the numbers in the README and `docs/strengths-and-limits.md`. For the Held-out Wiki, copy only
   `release-held-out/summary.json`, never `bench.json` or the reports, and check that its `wiki_commit`
   has `uncommitted_changes` set to false.
5. If extraction, search or judging changes again before the release, measure again.
