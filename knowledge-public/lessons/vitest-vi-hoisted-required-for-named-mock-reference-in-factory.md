---
title: Vitest: a vi.mock factory that references a named vi.fn needs vi.hoisted
type: pattern
tags: [vitest, mocking, hoisting, frontend-testing]
---

# vi.mock factories: closures over outer consts are safe, direct references are not

Vitest hoists every `vi.mock(...)` to the top of the module, before the `const` declarations below it. How a factory touches an outer variable decides what happens.

1. Closure reference (safe): `vi.mock('axios', () => ({ default: { get: vi.fn(url => Promise.resolve({ data: response })) } }))`. `response` is only read when the mock function is invoked at test time, after initialisation.

2. Direct reference (throws): `const postMock = vi.fn(...); vi.mock('axios', () => ({ default: { post: postMock } }))`. `post: postMock` is evaluated when the factory runs, at the hoisted position, before `postMock` exists. Result: `ReferenceError: Cannot access 'postMock' before initialization`, reported by Vitest as "make sure there are no top level variables inside, since this call is hoisted".

Tests that only check rendered output can use the closure form. Tests that also assert `expect(mockFn).toHaveBeenCalledWith(...)` need a named reference to the same instance, which is exactly the breaking case.

## Fix

```ts
const postMock = vi.hoisted(() =>
  vi.fn((url: string) => Promise.resolve({ data: {} }))
)
vi.mock('axios', () => ({ default: { post: postMock } }))
```

`vi.hoisted()` moves the initialisation of `postMock` to the same hoisted phase as `vi.mock`, so it exists when the factory runs.
