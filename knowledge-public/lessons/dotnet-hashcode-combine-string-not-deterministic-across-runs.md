---
title: .NET HashCode.Combine on strings is not deterministic across process runs, so a "seeded" Random built from it is flaky
type: pattern
tags: [dotnet, hashcode, flaky-test, string-hashing, review]
---

# HashCode.Combine(string, ...) is not stable across process runs

## Core claim

`var seed = HashCode.Combine("KEY", origin, destination); var rng = new Random(seed);` looks deterministic but is not across process launches. `HashCode.Combine` calls `GetHashCode()` on each argument, and .NET Core's `string.GetHashCode()` is randomized per process (a DoS mitigation). The docs say the result should not be persisted or used as a key; the flaky-test corollary is easy to miss.

## Instance

A test over synthetic offers from several providers (each seeded this way) failed once and passed twice on three runs of identical, unmodified code, unrelated to the PR under review.

## Rules

- Before blaming a PR for a test failure, check (1) whether the failing area appears in the PR's diff, and (2) whether the failing path builds a seed from `HashCode.Combine` with string arguments. If so, re-run the single test two or three times: a pass with zero code change confirms this flake class.
- Fix by deriving the seed from a stable hash (a manual FNV/djb2 over UTF-8 bytes, or a cryptographic hash), not `string.GetHashCode()` (also randomized).
- Treat "deterministic synthetic data" comments next to `HashCode.Combine` as a smell in any .NET repo.
