# Async Functions and impl Trait in Traits

> Sources: Rust RFC 3185, 2021-10-13; Rust RFC 3425, 2023-04-27; Rust RFC 3498, 2023-07-26
> Raw: [RFC 3185: static async fn in traits](../../raw/rust-language/2021-10-13-rfc-3185-static-async-fn-in-trait.md); [RFC 3425: return-position impl Trait in traits](../../raw/rust-language/2023-04-27-rfc-3425-return-position-impl-trait-in-traits.md); [RFC 3498: lifetime capture rules 2024](../../raw/rust-language/2023-07-26-rfc-3498-lifetime-capture-rules-2024.md)
> Updated: 2026-12-12

## Overview

A Rust trait can declare an `async fn`, and it can declare a function that returns `impl Trait`. Both mean "some type that behaves like this", without naming it. RFC 3185 introduced the first in 2021, and RFC 3425 generalized it in 2023. The main limit is that such traits generally do not work with dynamic dispatch (`dyn`).

## How It Works

The compiler turns the hidden return type into an associated type that has no name. Each implementation supplies its own type. An `async fn` is the special case in which the hidden type is a future.

## Implementing Such a Trait

> **Status: Disputed**
> RFC 3185 requires an `async fn` in a trait to be implemented with `async fn`; a normal function returning `impl Future` is an error. RFC 3425 allows the two forms to be used interchangeably, in the trait as well as in the implementation.

RFC 3185 already expected this. It said that allowing both would be possible once `impl Trait` worked in traits.

An implementation can also promise more than the trait, such as a concrete type. RFC 3425 requires the `#[refine]` attribute for this. Only code that knows the exact implementation can use the extra promise; generic code sees what the trait says.

## Dynamic Dispatch

> **Status: Disputed**
> RFC 3185 says a trait with an async function is not dyn safe. RFC 3425 lets such a trait be dyn safe if the method has a `where Self: Sized` bound. The method then does not exist on the `dyn` type.

Both RFCs give the same basic reason: a `dyn` type must name all associated types, and this one has no name.

## The async-trait Crate

Before the language supported this, programmers used the `async-trait` crate. It returns a boxed future, `Box<dyn Future>`.

- **Advantage:** traits stay dyn safe, so RFC 3185 expects the crate to remain useful.
- **Drawbacks:** every call allocates memory, and the trait must say in advance whether its futures are `Send`. It is also unsuitable for systems without the standard library.

## Lifetimes

> **Status: Disputed**
> Under RFC 3425, the hidden type in a trait may use a lifetime parameter only if the `impl Trait` type mentions it. RFC 3498 replaces this rule: in traits, all lifetime parameters in scope are captured, in every edition.

## See Also

- [Async and Await](async-await.md)
- [Lifetime Capture Rules](lifetime-capture-rules.md)
