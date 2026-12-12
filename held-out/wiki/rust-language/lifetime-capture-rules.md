# Lifetime Capture Rules

> Sources: Rust RFC 2394, 2018-03-30; Rust RFC 3498, 2023-07-26; Rust RFC 3617, 2024-04-03
> Raw: [RFC 2394: async/await](../../raw/rust-language/2018-03-30-rfc-2394-async_await.md); [RFC 3498: lifetime capture rules 2024](../../raw/rust-language/2023-07-26-rfc-3498-lifetime-capture-rules-2024.md); [RFC 3617: precise capturing](../../raw/rust-language/2024-04-03-rfc-3617-precise-capturing.md)
> Updated: 2026-12-12

## Overview

A Rust function can return `impl Trait`, a type whose real identity stays hidden. The compiler still has to know which borrowed data the hidden type may contain. A type that may contain a lifetime is said to capture it. Rust 2024 captures everything by default, and the `use<..>` syntax lets a programmer capture less.

## The Old Rules

In Rust 2021 and earlier, three related cases behaved differently:

| Case | Type parameters | Lifetime parameters |
| --- | --- | --- |
| `async fn` | captured | captured |
| function returning `impl Trait` | captured | only if mentioned in the bounds |

Programmers met the difference when they rewrote an `async fn` as a normal function. This simple function did not compile:

`fn foo<'a>(x: &'a ()) -> impl Sized { x }`

## The Workarounds

- **The outlives trick** adds `+ 'a`. It is easy to write but promises the wrong thing: that the result outlives `'a`, not that it contains it. It fails with several independent lifetimes.
- **The `Captures` trick** adds a helper trait that merely mentions the lifetime. It is correct but clumsy and not widely known.

RFC 2394 used the outlives form in 2018 to show what an `async fn` is equivalent to.

## The 2024 Rules

> **Status: Disputed**
> RFC 2394 says that `impl Trait` does not capture any lifetimes by default. RFC 3498 changes this for the 2024 edition: all type and lifetime parameters in scope are captured automatically.

Newer features, such as `impl Trait` in traits, follow the new rule in all editions. Ordinary functions follow it from the 2024 edition on.

## Capturing Too Much

A captured lifetime restricts the caller even if the hidden type never uses it. Some code that compiled in Rust 2021 would fail in Rust 2024 for this reason. RFC 3498 therefore made its rules depend on a way to capture precisely.

RFC 3617 supplies one. It overrides the automatic rule:

- `impl use<> Sized` captures nothing.
- `impl use<'a, T> Sized` captures only `'a` and `T`.

The syntax works in all editions. `use` was chosen because it is already a keyword. The RFC expected the first stable version to be limited: `use<..>` would have to list all type and const parameters in scope.

> **Status: Disputed**
> RFC 3498 names type alias `impl Trait` (TAIT) as another solution and says there is a consensus to stabilize it in some form. RFC 3617 says that much work on it remains, and that depending on it would add risk to the edition.

## See Also

- [Async and Await](async-await.md)
- [Async Functions and impl Trait in Traits](async-fn-in-traits.md)
- [Editions](editions.md)
