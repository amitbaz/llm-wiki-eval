# Async and Await

> Sources: Rust RFC 2394, 2018-03-30; Rust RFC 2592, 2018-11-09; Rust RFC 3185, 2021-10-13
> Raw: [RFC 2394: async/await](../../raw/rust-language/2018-03-30-rfc-2394-async_await.md); [RFC 2592: futures](../../raw/rust-language/2018-11-09-rfc-2592-futures.md); [RFC 3185: static async fn in traits](../../raw/rust-language/2021-10-13-rfc-3185-static-async-fn-in-trait.md)
> Updated: 2026-12-12

## Overview

`async` and `await` let Rust programmers write asynchronous code that reads like ordinary code. Calling an `async` function does not run it. It returns a future, a value that does its work only when something polls it. RFC 2394 proposed the syntax, and RFC 2592 added the matching `Future` trait to the standard library.

## Lazy Futures

In many other languages, calling an async function starts the work at once. In Rust nothing happens until the future is polled. The body then runs until the next `await` or return. Cancelling is simple: drop the future.

The cost is that setup code cannot run early inside an `async fn`. When that matters, write a normal function that does the setup and returns an `async` block.

## The Pieces

| Form | Example |
| --- | --- |
| async function | `async fn function(argument: &str) -> usize` |
| async closure | `async \|\| { ... }` |
| async block | `async { ... }` |

Closures and blocks can be marked `async move` to take ownership of the variables they use. The order of the two keywords is fixed. `async` and `await` became keywords with the 2018 edition.

> **Status: Disputed**
> RFC 2394 makes await a compiler built-in written as `await!(future)`, and leaves the final syntax open. RFC 3185, written in 2021 after the feature was stabilized, writes `.await` after the expression.

## Why the Signature Hides the Future

An `async fn` that returns `T` really returns `impl Future<Output = T>`. Rust shows the inner type, unlike C#, which shows the outer one. The main reason is lifetimes. The future stores all the arguments and so captures all their lifetimes. Writing that out by hand would be tedious.

## Futures and Executors

Polling gives one of two answers: `Poll::Ready` with the value, or `Poll::Pending`. A pending future keeps a `Waker`, and uses it to tell the executor when it is worth polling again. The executor runs tasks, which are like lightweight threads. Many tasks can share one operating system thread, so `poll` must return quickly and never block.

RFC 2592 defines only how these parts work together. It does not include an executor.

## From Futures 0.1

The `Future` trait began in the futures crate, whose version 0.1 came out in August of 2016. Three things changed on the way to the standard library:

- `poll` takes a pinned reference, so that a future can borrow from itself across an await.
- There is no built-in error type. A future that can fail returns a `Result`.
- The waker is passed explicitly instead of through thread-local storage.

A callback-based design was tried for several months before that. It needed memory allocation almost everywhere and made cancellation very hard.

## See Also

- [Async Functions and impl Trait in Traits](async-fn-in-traits.md)
- [Lifetime Capture Rules](lifetime-capture-rules.md)
- [Editions](editions.md)
