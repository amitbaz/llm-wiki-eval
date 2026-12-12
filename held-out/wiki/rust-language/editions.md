# Editions

> Sources: Rust RFC 3085, 2021-02-19; Rust RFC 3501, 2023-09-25
> Raw: [RFC 3085: Rust 2021 edition](../../raw/rust-language/2021-02-19-rfc-3085-edition-2021.md); [RFC 3501: Rust 2024 edition](../../raw/rust-language/2023-09-25-rfc-3501-edition-2024.md)
> Updated: 2026-12-12

## Overview

Rust promises that code which compiles today will keep compiling. Editions allow changes that would otherwise break that promise, such as a new keyword. Each crate chooses its edition, and crates from different editions work together. The editions so far are 2015, 2018 and 2021, with 2024 announced in RFC 3501.

## Principles

RFC 3085 lists its principles in order of priority:

1. Editions must not split the ecosystem.
2. Moving to a new edition is easy and largely automated.
3. Users decide when to move.
4. Rust should still feel like one language.
5. Editions are meant to be adopted.

New features should work in every edition whenever possible. New projects use the newest edition by default.

## What an Edition Can Change

Changes must be "skin deep": all code compiles to the same internal representation. An edition can add a keyword, change what closures capture or alter type inference. It cannot loosen the coherence rules, which must hold across all crates.

## Moving to a New Edition

1. Run `cargo fix --edition`. It rewrites the code so that it works in both the old and the new edition.
2. Change the `edition` value in `Cargo.toml`.
3. Run `cargo fix` again for changes that only the new edition allows.
4. Fix what is left by hand.

For Rust 2021 the goals were that 90% of crates would move without manual work, and that 75% of survey respondents in 2022 would be using the edition.

## How Often

> **Status: Disputed**
> RFC 3085 explicitly sets no schedule for editions, noting only that they have occurred every 3 years. RFC 3501 sets a three-year cadence as the intention, starting with a 2024 edition.

RFC 3501 gives the reason: it removes doubt about when to expect the next one. There are drawbacks. A change that just misses an edition may wait up to three more years, and deadlines cause stress for volunteers. If an edition does not have enough changes, the Leadership Council may skip it, delay it or release it without any.

## Big Event or Small Release

The 2018 edition was a "rallying point": it bundled migrations with a new book, new APIs and publicity. That attracted attention but put stress on the organization. It also confused users, who were unsure whether they needed the edition to get new features. The 2021 edition was deliberately low key.

## See Also

- [Lifetime Capture Rules](lifetime-capture-rules.md)
- [Minimum Supported Rust Version](minimum-supported-rust-version.md)
- [Let-Else and Let Chains](let-else-and-let-chains.md)
