# Build System Requirements

> Sources: PEP 518 (Brett Cannon, Nathaniel J. Smith, Donald Stufft), 2016-05-10
> Raw: [PEP 518](../../raw/python-packaging/2016-05-10-pep-0518-specifying-minimum-build-system-requirements-for-py.md)
> Updated: 2026-12-12

## Overview

PEP 518 introduced `pyproject.toml`, a file in which a project lists what must be installed before its build system can run. Before that, the information sat inside `setup.py`, which a tool could not run without already knowing its dependencies.

## The Problem With setup.py

Distutils was part of the standard library, so a `setup.py` that used it needed nothing else. With setuptools that changed: the dependency was recorded in a file that could not be executed without it. Setuptools offered a `setup_requires` argument, which had several problems:

- no other tool could read it without running `setup.py`;
- its items were installed only during the call to `setup()`;
- it could not include setuptools itself;
- pip and setuptools could both end up installing packages, so that users had to configure both.

As a result, `setup_requires` was rarely used, and pip simply assumed that every project needed setuptools.

## The [build-system] Table

The table has one mandatory key, `requires`, a list of PEP 508 dependency strings:

```toml
[build-system]
requires = ["setuptools"]
```

- If `pyproject.toml` is missing, or has no `[build-system]` table, tools should act as if it contained the example above.
- If the table is present but `requires` is missing, tools should treat it as an error.

PEP 518 covers only installing the build system. Running it is the subject of PEP 517.

## The [tool] Table

Any tool, not only build tools, can keep its settings in a sub-table of `[tool]`. A project may use `tool.$NAME` only if it owns the entry for `$NAME` on PyPI.

## Why TOML

The authors wanted a format that people can edit and that projects can easily bundle with their own code.

| Format | Main objection |
| --- | --- |
| JSON | hard to edit by hand and has no comments |
| YAML | its specification is 86 pages long, and it is not safe by default |
| configparser (INI) | has no specification, so versions of Python differ |
| Python literals | specific to Python, while other tools may need to read the file |

TOML was not in the standard library at the time, but the `pytoml` parser was only about 300 lines of pure Python.

## See Also

- [Project Metadata in pyproject.toml](project-metadata.md)
- [Declaring Dependencies](declaring-dependencies.md)
