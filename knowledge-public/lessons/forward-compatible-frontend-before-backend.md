---
title: Contract-first, forward-compatible frontend when its backend dependency is not merged yet
type: pattern
tags: [orchestration, frontend, api-contract, vitest]
---

# Forward-compatible frontend before backend in orchestrated step sequences

## Context

A task queue walks numbered subtasks without honoring declared dependencies, so a frontend panel can be picked up while the backend endpoint it needs is still in TODO. Two bad options: block the task (wastes the cycle) or code against a guessed API (ships a panel that breaks at runtime with a 404).

## Pattern

If the dependency's task description specifies its API contract clearly enough to type against, ship the frontend against that documented contract, with three levers:

1. Use the documented contract verbatim as the typed response (for example `POST /api/blog/{id}/preflight` returns `{ result, reasons }`).
2. Add an optional richer field for growth (`gates?: PreflightGate[]`). A normalizer returns it when present and otherwise synthesizes rows from the legacy fields, so the panel works on day one.
3. Degrade gracefully on 404: show "endpoint not yet available" inline instead of crashing, detected via `axios.isAxiosError(err) && err.response?.status === 404`.

Benefits: the frontend ships independently with no rebase pain, the backend owner gets a typed expectation as the spec, nothing crashes meanwhile, and the PR description names the dependency so the reviewer does not expect end-to-end proof yet.

Decision rule: dependency still TODO and contract clear, ship forward-compatibly. Contract is only a deliverable name with no shape: that is the one case where "needs input" is right.

## Side note: vitest in a Playwright-only frontend

Adding vitest to a codebase that already has Playwright specs makes vitest pick up `*.spec.ts` and fail ("Playwright Test did not expect test.use() to be called here"). Scope it:

```ts
export default defineConfig({
  test: {
    include: ['src/**/*.{test,spec}.{ts,tsx}'],
    exclude: ['node_modules', 'dist', 'tests/**', 'tests-examples/**'],
  },
});
```
