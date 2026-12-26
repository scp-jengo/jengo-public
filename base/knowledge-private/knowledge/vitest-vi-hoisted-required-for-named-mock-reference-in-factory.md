---
title: A vi.mock factory can reference a same-file response object via closure, but assigning a separately-declared vi.fn() by name into the factory's returned object throws a TDZ error unless wrapped in vi.hoisted()
source: frontend/src/pages/TopicClusters.test.tsx (seo-god), task 869ceckdb, 2026-08-03
type: pattern
date_integrated: 2026-08-03
tags: [vitest, mocking, hoisting, tdz, frontend-testing, seo-god]
relevance_to_jengo: This codebase's existing test convention (FaqGenerationPage.test.tsx) mocks axios by defining vi.fn(url => { ...use an outer const response object... }) inline inside vi.mock('axios', () => ({...})). That pattern silently breaks the moment a test also needs a NAMED reference to the mock function itself (e.g. to assert on call arguments) declared as a separate top-level const, unless vi.hoisted() is used.
---

# vi.mock factories: closures over outer consts are safe, direct references to outer consts are not

## Core Claim

Vitest hoists every `vi.mock(...)` call to the very top of the test module, before all other
top-level statements — including `const` declarations further down the same file. This creates
two subtly different outcomes depending on *how* a mock factory touches an outer variable:

1. **Closure reference (safe):** `vi.mock('axios', () => ({ default: { get: vi.fn(url => {
   if (url.includes(...)) return Promise.resolve({ data: someResponseObject }) }) } }))`.
   Here, `someResponseObject` is only read when the returned `vi.fn()` is actually **invoked**
   (at test-run time, well after the module has finished initializing all its top-level
   consts). The closure captures the *variable binding*, not its value at factory-definition
   time — so referencing a not-yet-initialized outer const inside it is fine.

2. **Direct assignment (throws):** `const postMock = vi.fn(...); vi.mock('axios', () => ({
   default: { post: postMock } }))`. Here, `post: postMock` evaluates `postMock` **immediately**
   when the factory function runs — which happens at the hoisted position, i.e. before
   `const postMock = vi.fn(...)` has executed. Result:
   `ReferenceError: Cannot access 'postMock' before initialization`, surfaced by Vitest as
   *"There was an error when mocking a module... make sure there are no top level variables
   inside, since this call is hoisted to top of the file."*

## Why This Matters

A test that only needs to check *rendered output* (like this codebase's existing
`FaqGenerationPage.test.tsx`) never needs case 2 — a closure is enough. But a test that also
needs to assert `expect(mockFn).toHaveBeenCalledWith(...)` needs a **named, stable reference**
to the exact mock function instance outside the factory — which is exactly the case that
breaks.

## The Fix

Wrap the mock function's creation in `vi.hoisted()`:

```ts
const postMock = vi.hoisted(() =>
  vi.fn((url: string, _data?: unknown, _config?: unknown) => {
    if (url === '/api/clusters/generate') return Promise.resolve({ data: generateResponse })
    return Promise.resolve({ data: {} })
  })
)

vi.mock('axios', () => ({ default: { post: postMock } }))
```

`vi.hoisted()` moves the **initialization of `postMock` itself** to the same hoisted phase as
`vi.mock` calls (in declaration order), so by the time `vi.mock`'s factory runs and reads
`postMock`, it has already been assigned. Note: the closure over `generateResponse` inside the
`vi.hoisted` callback is still safe by the same closure-defers-evaluation logic as case 1 above
— `generateResponse` is only read when the wrapped function is later *called*, not when
`vi.hoisted` itself runs.

## Actionable Takeaway

When writing a Vitest test in this codebase (or any Vitest codebase) that needs to assert on a
mocked module function's call arguments — not just its return value's effect on rendered
output — declare that function via `vi.hoisted(() => vi.fn(...))`, not a plain top-level
`const ... = vi.fn(...)` referenced by name inside a `vi.mock(...)` factory. Reserve the
plain-closure pattern for cases where only the *return value* needs to vary by input and no
external assertion on the mock itself is needed.
