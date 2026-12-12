# Project Metadata in pyproject.toml

> Sources: PEP 621, 2020-06-22; PEP 639, 2019-08-15; PEP 518, 2016-05-10
> Raw: [PEP 621](../../raw/python-packaging/2020-06-22-pep-0621-storing-project-metadata-in-pyproject-toml.md); [PEP 639](../../raw/python-packaging/2019-08-15-pep-0639-improving-license-clarity-with-better-package-metad.md); [PEP 518](../../raw/python-packaging/2016-05-10-pep-0518-specifying-minimum-build-system-requirements-for-py.md)
> Updated: 2026-12-12

## Overview

PEP 621 defines the `[project]` table of `pyproject.toml`, where a project records its core metadata, such as its name, version and dependencies, in a form every build back-end understands. Metadata written there is canonical: tools may not change it. Anything left for a tool to fill in must be listed as dynamic.

## Fields

| Field | Format | Notes |
| --- | --- | --- |
| `name` | string | the only field that must always be static |
| `version` | string | must follow PEP 440 |
| `description` | string | a one-line summary |
| `readme` | string or table | type is inferred from `.md` or `.rst` |
| `requires-python` | string | supported Python versions |
| `license` | table, later a string | see below |
| `authors`, `maintainers` | array of tables | `name` and `email`, both optional |
| `keywords`, `classifiers` | array of strings | |
| `urls` | table | label and URL |
| `dependencies` | array of strings | PEP 508 format |
| `optional-dependencies` | table of arrays | each key is an extra |

> **Status: Outdated** (2024)
> PEP 621 defines `license` as a table with either a `file` or a `text` key, and left out a string form so that a later PEP could add SPDX expressions. PEP 639 did so: the value is now a string, and the table form is deprecated. See [License Metadata](license-metadata.md).

## Entry Points

- `[project.scripts]` defines console scripts.
- `[project.gui-scripts]` defines scripts with a graphical interface.
- `[project.entry-points]` holds all other groups, one level deep.

Back-ends must raise an error if `console_scripts` or `gui_scripts` appears under `[project.entry-points]`, because those groups have their own tables.

## Dynamic Fields

A field in `dynamic` is one that the author deliberately left for a tool to provide. This makes the intent clear when a field is missing. Back-ends must raise an error if:

- `name` is listed as dynamic;
- a field is both given and listed as dynamic;
- a required field is neither given nor listed;
- a field is listed but the back-end cannot provide it.

If there is no `[project]` table at all, the back-end provides every field.

## What It Leaves Out

PEP 621 covers only the fields of the core metadata specification. Tools may not add their own fields to `[project]`; they use the `[tool]` table from [PEP 518](build-system-requirements.md). Questions such as which files go into a wheel are left to each back-end.

## See Also

- [License Metadata](license-metadata.md)
- [Declaring Dependencies](declaring-dependencies.md)
- [Build System Requirements](build-system-requirements.md)
