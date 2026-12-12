# License Metadata

> Sources: PEP 639, 2019-08-15; PEP 621, 2020-06-22
> Raw: [PEP 639](../../raw/python-packaging/2019-08-15-pep-0639-improving-license-clarity-with-better-package-metad.md); [PEP 621](../../raw/python-packaging/2020-06-22-pep-0621-storing-project-metadata-in-pyproject-toml.md)
> Updated: 2026-12-12

## Overview

PEP 639 gives Python packages one precise way to state their license: an SPDX license expression, such as `MIT AND (Apache-2.0 OR BSD-2-Clause)`, with the license texts shipped alongside. It replaces several older and often ambiguous fields, and raises the Core Metadata version to 2.4.

## Why a Change Was Needed

License information could be recorded in several fields, each with limits. Classifiers were a particular problem: `License :: OSI Approved :: BSD License` does not say which BSD license applies, and classifiers cannot describe a choice of licenses or bundled code under another license. On average, Python packages had more ambiguous and missing license information than other common ecosystems.

## In pyproject.toml

```toml
[project]
license = "MIT"
license-files = ["LICEN[CS]E*", "AUTHORS*"]
```

- `license` is a string that holds a valid SPDX expression.
- `license-files` is a list of glob patterns, relative to `pyproject.toml`. Build tools must raise an error if a pattern matches no file. Patterns may not use `..` or start with a slash, and an empty list means that no license files are included.

For a license that is not on the SPDX list, use a custom identifier of the form `LicenseRef-[idstring]`. The idstring may contain letters, numbers, `.` and `-`, but not underscores or spaces.

## In the Core Metadata

| New field | Content |
| --- | --- |
| `License-Expression` | the SPDX expression |
| `License-File` | the path of one license file; can appear several times |

License files keep their relative paths everywhere. In a [wheel](wheel-format.md) and in an installed project they are stored in `.dist-info/licenses`. Their content must be UTF-8 text.

## What Is Deprecated

> **Status: Outdated** (2024)
> PEP 621 defined `license` as a table with a `file` or `text` key. PEP 639 deprecates that form in favor of the string, along with the old `License` core metadata field and all license classifiers.

- A package may not have both `License` and `License-Expression`. If both are present, tools must read `License-Expression` and ignore the other.
- No new license classifiers may be added to PyPI.
- Using `license-files` together with a `license` table is an error.

## What PyPI Checks

PyPI must reject uploads whose `License-Expression` is not valid, and may reject identifiers that SPDX has deprecated. For metadata version 2.4 or higher it must also reject uploads that lack the license files they list.

## Converting Old Metadata

Tools may not turn classifiers or old license text into an SPDX expression on their own. They must inform the user and get a clear confirmation first.

## See Also

- [Project Metadata in pyproject.toml](project-metadata.md)
- [The Wheel Format](wheel-format.md)
