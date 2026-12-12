# Declaring Dependencies

> Sources: PEP 621, 2020-06-22; PEP 723 (Ofek Lev), 2023-08-04; PEP 735 (Stephen Rosen), 2023-11-20; PEP 518, 2016-05-10
> Raw: [PEP 621](../../raw/python-packaging/2020-06-22-pep-0621-storing-project-metadata-in-pyproject-toml.md); [PEP 723](../../raw/python-packaging/2023-08-04-pep-0723-inline-script-metadata.md); [PEP 735](../../raw/python-packaging/2023-11-20-pep-0735-dependency-groups-in-pyproject-toml.md); [PEP 518](../../raw/python-packaging/2016-05-10-pep-0518-specifying-minimum-build-system-requirements-for-py.md)
> Updated: 2026-12-12

## Overview

Python has several standard places to declare dependencies, each for a different purpose: what a package needs to run, what it needs to build, what its developers need, and what a single script needs. All of them use TOML and PEP 508 dependency strings.

| Purpose | Where | Defined by | Published with the package |
| --- | --- | --- | --- |
| Building | `[build-system]` | PEP 518 | no |
| Running | `[project]`, `dependencies` | PEP 621 | yes |
| Optional features (extras) | `[project.optional-dependencies]` | PEP 621 | yes |
| Development and non-package projects | `[dependency-groups]` | PEP 735 | no |
| A single script | a comment block in the script | PEP 723 | not applicable |

## Dependency Groups

Dependency Groups cover two needs that had no standard answer: development dependencies of packages, and dependencies of projects that are not packages, such as data science projects.

```toml
[dependency-groups]
test = ["pytest", "coverage"]
typing = ["mypy", "types-requests"]
typing-test = [{include-group = "typing"}, {include-group = "test"}, "useful-types"]
```

An include inserts the contents of another group at that position. Tools should not remove duplicates, and includes may not form a cycle.

### Why Not requirements.txt or Extras?

- **`requirements.txt`** is not standardized. Its files have no fixed names, can contain pip options, and need one file per list.
- **Extras** are published as part of a package's public interface, and cannot be installed without the package itself and its dependencies.

Installing a Dependency Group does not install the current project. Build back-ends must not include groups in the metadata of built distributions.

### Limits

Groups accept only PEP 508 strings and includes. Path dependencies and editable installs are left out, because they are not standardized well enough. Tools should report data they do not recognize, but only in the groups they actually use.

## Inline Script Metadata

A script shared as a single file has no `pyproject.toml`. PEP 723 lets it carry its own metadata in a comment block:

```python
# /// script
# requires-python = ">=3.11"
# dependencies = [
#   "requests<3",
#   "rich",
# ]
# ///
```

The block may contain `dependencies`, `requires-python` and a `[tool]` table. A script runner must raise an error if it cannot provide the dependencies, and should do so if no suitable Python version is available. Two `script` blocks in one file are an error.

### Why Not Read the Imports?

Import names do not always match package names, and several packages can provide the same import. Guessing would also let someone break or attack scripts by uploading a package with a matching import name.

### Security

Running an unknown script with such a tool can download and install arbitrary code. The PEP's answer is the usual one: review code before running it.

## See Also

- [Project Metadata in pyproject.toml](project-metadata.md)
- [Build System Requirements](build-system-requirements.md)
