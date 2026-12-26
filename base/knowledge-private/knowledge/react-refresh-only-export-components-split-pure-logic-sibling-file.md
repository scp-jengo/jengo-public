---
title: react-refresh/only-export-components forces pure logic out of a component file, into a sibling state module
source: task 869ceckam (seo-god, AI Content Scoring pre-publish quality gate), 2026-08-03
type: pattern
date_integrated: 2026-08-03
tags: [react, vite, eslint, react-refresh, frontend-pattern, seo-god]
relevance_to_jengo: recurring codegen decision in any Vite+React frontend Jengo touches — writing a component file that also exports plain helper functions/constants will fail lint, and the fix is a specific, discoverable split, not a suppression
---

# react-refresh/only-export-components forces pure logic out of a component file

## Core Claims

1. Vite's React fast-refresh ESLint rule (`react-refresh/only-export-components`) fails when a
   `.tsx` component file also exports plain functions (not components) — e.g. a gate-decision
   helper like `isPublishBlocked(scores)`.
2. It does NOT flag plain `export const X = <primitive>` (a number/string constant) when the
   project's eslint config sets `{ allowConstantExport: true }` for the rule — confirmed by
   observing `export const PASS_THRESHOLD = 70` pass cleanly in the same file that flagged its
   sibling functions.
3. It does NOT flag `export interface`/`export type` — TypeScript type-only exports are erased at
   compile time and are not real runtime exports, so fast-refresh has nothing to invalidate.
4. The fix is not `// eslint-disable-next-line` — that suppresses a rule that exists because
   mixing component and non-component exports in one file genuinely breaks hot-reload
   correctness (the whole file gets treated as a component boundary and non-component exports
   can silently go stale after a fast-refresh cycle).

## Key Concepts

- **Fast refresh (React Refresh)**: Vite/CRA's HMR mechanism for React components. It works by
  assuming a module either exports only components, or is a plain module. Mixed exports break
  its ability to safely swap the component without a full reload.
- **The established codebase split pattern**: this repo (seo-god) already had the correct
  convention BEFORE this task, in `frontend/src/components/PrePublishGatePanel.tsx` +
  `frontend/src/components/PrePublishGatePanel/state.ts` (a same-named sibling *folder*
  containing the pure state/logic, imported back into the `.tsx` file). Git/the filesystem
  happily let a file `Foo.tsx` and a directory `Foo/` coexist in the same parent — this is not
  a special convention Jengo invented, it already existed once elsewhere in the codebase and was
  simply not obvious until grepped for.

## Architecture / Mechanism

Component file (`Foo.tsx`):
```tsx
import { PASS_THRESHOLD, type Scores } from './Foo/gate'
// ...component definition only, no plain function exports...
export default Foo
```

Sibling pure-logic file (`Foo/gate.ts`):
```ts
export const PASS_THRESHOLD = 70
export interface Scores { ... }
export function getFailingAxes(scores: Scores | null) { ... }
export function isGateBlocked(scores: Scores | null, override: boolean) { ... }
```

Consumers that need the pure logic (e.g. a parent page like `BlogEditPage.tsx`) import directly
from the sibling file (`'../components/Foo/gate'`), not by re-exporting through `Foo.tsx` — a
re-export would reintroduce the same mixed-export problem in `Foo.tsx`.

This split has a second benefit beyond satisfying the lint rule: the pure logic becomes trivially
unit-testable with `vitest` (`Foo/gate.test.ts`) without needing `@testing-library/react` or a
DOM environment — exactly the pattern `PrePublishGatePanel/state.test.ts` already used.

## Implications for Jengo

- When writing a new React component in a Vite project that needs accompanying pure
  logic/constants (gate/threshold decisions, formatters, parsers), default to the two-file split
  from the start rather than writing everything into the `.tsx` file and discovering the lint
  error afterward.
- Before assuming a lint rule failure needs a suppression comment, check whether the codebase
  already has an established structural fix for that exact rule elsewhere (grep for the rule
  name's likely symptom, or for a sibling `ComponentName/` folder next to an existing
  `ComponentName.tsx`).
- This also produces a smaller, more reviewable diff: pure logic is unit-tested directly, and the
  component file itself only needs to be sanity-checked for wiring, not re-derive the boundary
  logic in a review.

## Connections to Existing Knowledge

- General instance of "match the codebase's existing convention rather than inventing a new one"
  — the same spirit as `[[implementation-time-architecture-discovery]]` and other memories noting
  that grepping for a sibling pre-existing pattern before writing new code avoids rework.

## Actionable Takeaways

- On any `react-refresh/only-export-components` failure: split non-component exports into a
  sibling `ComponentName/<name>.ts` file; do not disable the rule.
- Constants (primitives) usually don't need to move — check the project's eslint config for
  `allowConstantExport` before assuming they do.
- Point downstream consumers at the sibling file directly; don't re-export through the component
  file.
