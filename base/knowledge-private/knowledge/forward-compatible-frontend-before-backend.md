---
id: forward-compatible-frontend-before-backend
domain: forward
---
# Forward-compatible frontend before backend in orchestrated step sequences

**Date:** 2026-05-10
**Source task:** 869d7xu1t (Step 10 — Pre-Publish QA Gate panel) in pSEO Velocity Integration umbrella 869d7x2fn

## Context

The orchestrator queues numbered subtasks (Step 1..18) in a single umbrella. Steps have explicit
dependencies (`depends_on`) — Step 10 (frontend panel) depends on Step 4 (backend `/preflight`
endpoint). But the orchestrator does NOT respect dependency ordering when picking the next
TODO task — it just walks the list. So the frontend task fires while its backend dependency
is still in TODO and the endpoint doesn't exist yet.

Two failure modes I have to avoid:
1. **Block the task** as `needs input` — wastes the queued cycle; orchestrator re-fires later.
2. **Implement against a fictional API** — the panel ships, breaks the editor at runtime when
   `/preflight` returns 404, and the next session has to clean it up.

## The pattern: contract-first forward-compatible frontend

When a frontend task queues before its backend dependency, ship the frontend against the
**documented contract from the dependency's task description**, not a guessed shape. Add three
forward-compatibility levers:

### 1. Use the documented contract verbatim
Step 4's task description specifies `POST /api/blog/{id}/preflight` returns `{ result, reasons }`.
Use that exact shape as the typed response.

### 2. Add a "richer shape" optional field for forward growth
The panel needs per-gate structure (icons, hard/soft, expand-for-detail) that the minimal
`{ result, reasons }` doesn't carry. Define an *optional* `gates?: PreflightGate[]` field. When
the backend grows it (Step 4 second iteration, or Step 11+), the panel uses it directly. Until
then, synthesize a single row from the legacy fields.

```ts
export function normalizePreflight(response: PreflightResponse): PreflightGate[] {
  if (response.gates && response.gates.length > 0) return response.gates;
  // synthesize from { result, reasons } so the panel works on day 1
}
```

### 3. Graceful 404 fallback
When the endpoint doesn't exist yet, surface the unavailability inline ("Preflight endpoint not
yet available — Step 4 backend pending") instead of crashing the editor. Detect via
`axios.isAxiosError(err) && err.response?.status === 404`.

## Why this works for orchestrator-style task queues

- **Frontend ships independently** — no rebase pain when Step 4 lands later.
- **Step 4 owner has a verified contract** — frontend's typed expectations are the spec.
- **No editor breakage in the meantime** — degrades visibly but doesn't crash.
- **PR description names the dependency** so reviewer doesn't expect e2e proof yet.

## Decision rule

If a queued task's dependency is still TODO **and** the dependency's task description specifies
its API contract clearly enough to type against → ship frontend forward-compatibly.

If the contract isn't clear (just a deliverable name with no shape) → that's the only case
where `needs input` is right.

## Side artifact: vitest on a Playwright-only frontend

Adding vitest to a codebase that already uses Playwright (`tests/e2e/*.spec.ts`) requires
explicit scoping or vitest picks up Playwright's `*.spec.ts` files and errors with
"Playwright Test did not expect test.use() to be called here." Fix:

```ts
// vitest.config.ts
export default defineConfig({
  test: {
    include: ['src/**/*.{test,spec}.{ts,tsx}'],
    exclude: ['node_modules', 'dist', 'tests/**', 'tests-examples/**'],
  },
});
```

This is reusable for any future SEO God frontend task that adds unit tests.

## Cross-connections

- Links to existing `agent-direction-ordinary-voice-why.md` knowledge: Cursor/AI agent
  contract failures cascade exactly when the contract isn't named precisely. Forward-compat
  via documented contract is the structural fix.
- Links to `eu-dsa-beast-system-scaffolding.md` precision/helplessness asymmetry: precise
  contract = precision; vague deliverable = helplessness. Same pattern at code level.
