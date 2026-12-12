# Minimum Supported Rust Version

> Sources: Rust RFC 2495, 2018-06-28; Rust RFC 3537, 2023-11-14
> Raw: [RFC 2495: minimum supported Rust version](../../raw/rust-language/2018-06-28-rfc-2495-min-rust-version.md); [RFC 3537: MSRV-aware resolver](../../raw/rust-language/2023-11-14-rfc-3537-msrv-resolver.md)
> Updated: 2026-12-12

## Overview

The minimum supported Rust version (MSRV) is the oldest Rust version that can build a crate. RFC 2495 let authors declare it in `Cargo.toml`. RFC 3537 went further and made Cargo prefer dependencies that fit it. Without this, developers on older Rust versions must find working dependency versions by trial and error.

## Declaring It

> **Status: Disputed**
> RFC 2495 calls the field `rust`, as in `rust = "1.30"`, and lists its name as an open question. RFC 3537 describes the field as `rust-version`.

The value is a plain version number without range operators, and it must not be older than the first version that supports the crate's edition. Cargo has supported the field since Rust 1.56.0. Older versions ignore it and show a warning.

If the installed Rust is too old for a dependency, Cargo stops with an error that names the version required.

> **Status: Disputed**
> To turn the check off, RFC 2495 proposes a `--no-msrv-check` flag, while RFC 3537 refers to `--ignore-rust-version`.

A declared version is only a claim. Testing on that version is the only way to know that the crate works with it.

## How Common It Is

RFC 3537 counted 137,569 packages, of which 6.4% declared the field. Among packages published since the start of 2023, the share was 13.8%. Most users are on recent versions: a crate that supports Rust versions about a year old is compatible with 98.766% of requests.

## Choosing Dependencies

> **Status: Disputed**
> RFC 2495 imagines that Cargo will select only compatible versions, and report an error if there are none. RFC 3537 makes compatibility a preference: Cargo picks a compatible version when there is one, and otherwise an incompatible one.

The new behavior belongs to version 3 of the resolver, which becomes the default with the next edition. If a project does not declare an MSRV, Cargo uses the version of the installed compiler. `cargo add` also picks a compatible version and warns that a newer one exists.

Projects that want to test against the newest dependencies can set `CARGO_RESOLVER_PRECEDENCE=maximum`.

## Is Raising It a Breaking Change?

Opinions differ. Treating it as breaking is careful, but it leads to many major versions and slows the adoption of new features. Treating it as minor can break builds for people on old compilers. RFC 2495 hoped that better version selection would end the debate. RFC 3537 argues that the cost of supporting old versions should fall on those who use them, not on maintainers.

## See Also

- [Editions](editions.md)
