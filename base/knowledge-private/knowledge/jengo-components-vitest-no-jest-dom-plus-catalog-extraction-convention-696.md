---
title: jengo-components repo — Vitest has no jest-dom matchers + COMPONENTS.md catalog rows mark extraction via "(this repo: ...)"
source: JengoWork task 696 (jengo-components, PaginationControls + TreeView extraction)
type: pattern
date_integrated: 2026-09-05
tags: [jengo-components, vitest, testing-library, jsdom, react, catalog-convention]
relevance_to_jengo: jengo-components extraction is a recurring, high-frequency task type (14+ prior extractions per the worktree list) — both findings save a repeat-debugging cycle on the next one.
---

## 1. The repo's shared component template has no `@testing-library/jest-dom` setup

Every `react/*/*/vitest.config.ts` in this repo (copied from `react/auth/permission-gate/`,
itself the template every later extraction copies) is just:

```ts
import { defineConfig } from 'vitest/config';
export default defineConfig({ test: { environment: 'jsdom' } });
```

No `setupFiles` importing `@testing-library/jest-dom/vitest`, and no such import in any
existing test file either — `permission-gate`'s own test suite only ever uses
`toBeTruthy()`/`toBeNull()`. A new test file that reaches for a jest-dom matcher
(`toBeDisabled()`, `toBeInTheDocument()`, `toHaveClass()`, etc.) fails immediately with
`Error: Invalid Chai property: toBeDisabled` — has nothing to do with the assertion being
wrong, just the matcher not being registered.

**Fix:** either add the import + `setupFiles` yourself (extra dependency + config diff from
every sibling folder), or — simpler, matches the existing convention — assert on the raw DOM
property instead: `(screen.getByText('Previous') as HTMLButtonElement).disabled` (boolean),
`element.classList.contains('...')`, etc. Confirmed working in this session's PR #31
(pagination-controls + tree-view, 28/28 tests) with zero jest-dom dependency added.

## 2. `fireEvent.click()` on a `<button type="submit">` does not reliably trigger the form's `onSubmit` in this jsdom/RTL/Vitest combo

A form styled like:

```tsx
<form onSubmit={submitJump}>
  <input ... />
  <button type="submit">Go</button>
</form>
```

tested with `fireEvent.click(screen.getByText('Go'))` never fires `submitJump` — the spy
records zero calls, with no error. This is despite jsdom 25.x nominally supporting
click-triggers-submit for a real `<button type="submit">` inside a `<form>`.

**Fix:** dispatch the submit event directly against the form element:

```tsx
const input = screen.getByLabelText('Jump to page') as HTMLInputElement;
fireEvent.change(input, { target: { value: '999' } });
fireEvent.submit(input.closest('form')!);
```

This is the standard, more reliable RTL pattern for form tests generally — reach for it by
default for any form-submit assertion in this repo rather than clicking the submit button and
assuming the browser-native click→submit chain fires in jsdom.

## Bonus: the catalog-extraction naming convention in `COMPONENTS.md`

Not previously written down explicitly anywhere, but consistently followed across every
section (`react/auth`, `react/chat`, `react/data`): a catalog row for a component that has been
IDENTIFIED as a good extraction candidate but not yet extracted into this repo has a `Source`
column pointing only at the external project path (e.g.
`a client-platform/backend/frontend/src/components/PaginationControls.jsx`). Once actually
extracted, the same row's `Source` gains a `(this repo: react/data/pagination-controls/...)`
suffix, and `Quality` is typically downgraded from the source's `production` to `solid` — the
freshly-extracted, generalized version hasn't been proven in a live production app yet, even if
the original in-place code had been.

When picking up a jengo-components extraction task: grep `COMPONENTS.md` for the target
component's existing row FIRST (it usually already exists as an un-extracted candidate row —
that's how these tasks get sourced in the first place) and edit that row in place rather than
appending a new one.

## Reuse

Any future jengo-components extraction task involving component tests with disabled-state
assertions or form-submit assertions should skip straight to the fixes above instead of
re-discovering the same two dead ends. The COMPONENTS.md convention applies to every future
extraction task in this repo, not just react/data.
