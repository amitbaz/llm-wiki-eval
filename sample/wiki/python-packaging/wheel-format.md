# The Wheel Format

> Sources: PEP 427 (Daniel Holth), 2012-09-20; PEP 639, 2019-08-15; PEP 658, 2021-05-10
> Raw: [PEP 427](../../raw/python-packaging/2012-09-20-pep-0427-the-wheel-binary-package-format-1-0.md); [PEP 639](../../raw/python-packaging/2019-08-15-pep-0639-improving-license-clarity-with-better-package-metad.md); [PEP 658](../../raw/python-packaging/2021-05-10-pep-0658-serve-distribution-metadata-in-the-simple-repositor.md)
> Updated: 2026-12-12

## Overview

A wheel is a ZIP archive with the extension `.whl` that holds a Python package almost exactly as it will be installed. Because nothing has to be built on the user's machine, installers do not need to know about build systems. Version 1.0 of the format was accepted on 16th February, 2013.

## File Names

`{distribution}-{version}(-{build tag})?-{python tag}-{abi tag}-{platform tag}.whl`

For example, `distribution-1.0-1-py27-none-any.whl` is the first build of version 1.0, for any implementation of Python 2.7, with no ABI and for any platform. The build tag is optional, must start with a digit, and breaks ties between otherwise equal names.

## Contents

| Path | Content |
| --- | --- |
| root | files for `purelib` or `platlib`, usually both `site-packages` |
| `{name}-{version}.dist-info/` | metadata |
| `{name}-{version}.data/` | files that go elsewhere, such as scripts and headers |

The `.dist-info` directory has at least three files:

- `METADATA`, the package metadata;
- `WHEEL`, information about the archive itself, including the format version;
- `RECORD`, a list of the files with their hashes.

A wheel does not contain `setup.py` and normally has no `.pyc` files. Since PEP 639, wheels that declare license files also store them in `.dist-info/licenses`; see [License Metadata](license-metadata.md).

## Installation

1. **Unpack.** The installer checks the format version, then unpacks the archive into `site-packages`. It warns if the minor version is newer than it supports, and stops if the major version is.
2. **Spread.** It moves the contents of `.data` to their destinations, points scripts that start with `#!python` at the right interpreter, updates `RECORD` and compiles `.py` files.

## Hashes and Signatures

Every file except `RECORD` and its signature files must have a hash in `RECORD`, using sha256 or better; md5 and sha1 are not allowed. Installers must check these hashes and fail if a file is missing or does not match. Signatures, in `RECORD.jws` or `RECORD.p7s`, are optional, and installers do not have to understand them.

## Wheel and Egg

Wheel is an installation format, while the older egg format can be imported directly. Wheels are less tied to one Python version, and their names can state compatibility with several versions, implementations and platforms.

## Reading Metadata Without Downloading

A package index can serve a wheel's `METADATA` file separately, so that tools can read its dependencies without fetching the wheel. See [The Package Index API](package-index-api.md).

## See Also

- [The Package Index API](package-index-api.md)
- [License Metadata](license-metadata.md)
