# The Package Index API

> Sources: PEP 503 (Donald Stufft), 2015-09-04; PEP 658 (Tzu-ping Chung), 2021-05-10; PEP 691, 2022-05-04
> Raw: [PEP 503](../../raw/python-packaging/2015-09-04-pep-0503-simple-repository-api.md); [PEP 658](../../raw/python-packaging/2021-05-10-pep-0658-serve-distribution-metadata-in-the-simple-repositor.md); [PEP 691](../../raw/python-packaging/2022-05-04-pep-0691-json-based-simple-api-for-python-package-indexes.md)
> Updated: 2026-12-12

## Overview

Installers such as pip find packages through the "simple" repository API, named after PyPI's base URL, `https://pypi.org/simple/`. PEP 503 documented it as a set of HTML pages. PEP 658 made package metadata available without downloading the package, and PEP 691 added a JSON version of the same data.

## Pages and URLs

- The root page lists every project.
- `/<project>/` lists the files of one project.

Project URLs use the normalized name: lowercase, with every run of `.`, `-` or `_` replaced by a single `-`. A repository may redirect other spellings, but clients must not rely on it. All page URLs must end with a slash.

In the HTML version, each project or file is an anchor element. A file's URL should carry a hash, such as `#sha256=<value>`, and the link can have further attributes:

| HTML attribute | JSON key | Meaning |
| --- | --- | --- |
| `data-requires-python` | `requires-python` | the Python versions the file supports |
| `data-gpg-sig` | `gpg-sig` | whether a GPG signature exists, at the same URL plus `.asc` |
| `data-dist-info-metadata` | `dist-info-metadata` | whether the metadata is served separately |
| `data-yanked` | `yanked` | whether the file has been withdrawn, and why |

## Metadata Without the Package

Choosing between versions used to mean downloading whole packages only to read their dependencies. With PEP 658 a repository can serve the metadata file on its own, at the package URL plus `.metadata`. It should give the file's hash as the attribute's value, or `true` if there is none. If the attribute is missing, tools download the package as before.

Putting the metadata on the project page was rejected, because lists of dependencies can be very long and most are never needed.

## The JSON Version

PEP 691 gives two reasons to move away from HTML: parsing HTML5 correctly needs more than the standard library offers, and HTML is designed for documents, not data. The URLs and the content stay the same, and so does the API version, 1.0.

- Every response is an object with a `meta` key that holds the `api-version`.
- `hashes` must always be present, even if empty. At least one secure hash should be included, and `sha256` is recommended.
- Clients must ignore keys they do not know.
- Projects and files come in no guaranteed order.

### Choosing a Format

The client lists the formats it accepts in the HTTP `Accept` header, and the server picks one:

- `application/vnd.pypi.simple.v1+json`
- `application/vnd.pypi.simple.v1+html`
- `text/html`, an alias for the HTML version

Only the major version appears in the name. A client can ask for `latest`, but is advised to name the versions it supports. If the server supports none of the requested formats, it can send a default one, or answer with `406 Not Acceptable` or `300 Multiple Choices`; the last is strongly discouraged. Servers must always send a `Content-Type` header.

## See Also

- [The Wheel Format](wheel-format.md)
- [Project Metadata in pyproject.toml](project-metadata.md)
