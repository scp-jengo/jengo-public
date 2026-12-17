---
title: Passing unit tests do not prove the TypeScript build is clean
type: lesson
tags: [engineering, review, process]
---

# Passing unit tests do not prove the TypeScript build is clean

In a TypeScript, Vite and Vitest project, `npm test` and `npm run build` (usually `tsc -b && vite build`) check different things. Vitest strips types and runs; `tsc -b` type-checks the whole project. A PR's own new test file can contain a real type error and stay 100% green under `npm test`; it appears only in the production build.

A PR claimed "frontend: build clean, 70/70 tests pass", but a review in a clean worktree found the tests passing and `npm run build` failing with a TS2322: a mock variable's inferred type was reassigned to a third object literal with an incompatible shape.

Rule: when verifying a frontend PR, run both the tests and the real build script, and do not accept "build clean" unless the build command was actually run. This is different from invoking `tsc --noEmit` incorrectly against a root config that only has project references (a silent no-op).
