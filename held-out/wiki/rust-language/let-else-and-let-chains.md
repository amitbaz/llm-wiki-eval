# Let-Else and Let Chains

> Sources: Rust RFC 2497, 2018-07-13; Rust RFC 3137, 2021-05-31
> Raw: [RFC 2497: if-let chains](../../raw/rust-language/2018-07-13-rfc-2497-if-let-chains.md); [RFC 3137: let-else](../../raw/rust-language/2021-05-31-rfc-3137-let-else.md)
> Updated: 2026-12-12

## Overview

Rust's `if let` runs code when a value matches a pattern. Two RFCs extend the idea to reduce nesting. Let chains combine several patterns and conditions in one `if`. Let-else handles the case in which the pattern does not match and lets the normal path continue without indentation.

## Let-Else

`let Some(a) = an_option else { return; };`

If the pattern matches, `a` is available in the code that follows. If not, the `else` block runs, and it must leave the surrounding code with `return`, `break`, `continue`, a panic or something similar. This keeps the error case next to the condition that causes it.

It works with any enum. That is its advantage over `ok_or_else` with `?`, which works only for `Option` and `Result`.

Two kinds of expression are not allowed before `else` unless they are in parentheses:

- those that end with `}`, to avoid confusing sequences such as `else {} else {}`
- those that are only an `&&` or `||` expression

The second rule leaves room for combining let-else with let chains later.

## Let Chains

`if let A(x) = foo() && let B(y) = bar(x) { ... }`

Each part is evaluated only if the previous parts matched, so `bar` can use `x`. Matching on a pair, `(foo(), bar())`, always runs both functions and cannot pass `x` along. Chains also avoid repeating the same `else` code at each level of nesting. They work in `while` loops too.

`let PAT = EXPR` does not become an expression. It cannot be stored in a `bool` variable.

> **Status: Outdated** (2026-12-12)
> RFC 2497 aimed to make let chains possible in Rust 2018. RFC 3137, written in 2021, describes them as still unimplemented.

## Changing Old Code

Let chains change how existing code is read. In `if let PAT = a && b`, the `&&` used to belong to the expression on the right. With the RFC it separates two conditions. The RFC expects this to affect very little code, and proposed a warning in Rust 2015 and an error in Rust 2018 before the new meaning takes effect.

## Alternatives

- `match` can express both, but takes more lines.
- Macros exist: `if_chain!` for chains and `guard!` for let-else. Readers must learn them first, and the `guard` crate was not widely used.
- Swift has a `guard let` statement that does the same as let-else. Rust did not adopt an extra keyword, so that every statement that introduces a variable still starts with `let`.
- An earlier RFC from 2015 first proposed `if !let`, which was found less clear.

## See Also

- [Editions](editions.md)
