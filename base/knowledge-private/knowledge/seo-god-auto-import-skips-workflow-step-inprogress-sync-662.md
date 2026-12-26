---
title: SEO God DashboardPage — auto-triggered import skips the updateStepStatus('in_progress') call its manual siblings include, desyncing the workflow UI
source: Task 662 (JengoWork board 5, "Auto-import fails on website open"), PR #700, 2026-08-25
type: pattern
date_integrated: 2026-08-25
tags: [seo-god, react, dashboard, workflow-state, review-finding, ui-desync]
relevance_to_jengo: DashboardPage.tsx tracks import progress across THREE loosely-coupled state slices that only stay in sync because every existing trigger handler happens to touch all three the same way — a new handler that copies two of the three silently breaks the UI for the entire duration of the async operation, with zero test coverage catching it.
---

# SEO God DashboardPage — auto-import skips the `updateStepStatus('in_progress')` call its manual siblings include

## Core Claims

1. `frontend/src/pages/DashboardPage.tsx`'s workflow "Import" step card renders based on **three
   independently-updated pieces of state**, not one: (a) `importProgress` (React state, driven by
   polling `/api/wordpress/websites/{id}/import/progress` every 500ms while
   `importProgress.status === 'importing'`), (b) `steps` (React state array of `WorkflowStep`,
   only ever written by `loadWorkflowStatus()` — called once on mount — or by `updateStepStatus()`
   — called explicitly by trigger handlers), and (c) the backend's own persisted workflow-step
   status (`/api/workflow/{id}/status`, read by `loadWorkflowStatus`).
2. The progress-bar UI (`step.id === 'import' && step.status === 'in_progress' && ...`, line ~1252)
   gates on slice (b), the `steps` state — NOT on `importProgress.status`. Both of this codebase's
   existing manual-trigger handlers (`retryImport`, `handleReimport`) call
   `await updateStepStatus('import', 'in_progress')` **before** firing the full-crawl POST, which
   both sets local `steps` state immediately and persists it to the backend. A new auto-trigger
   handler (`startImportIfNeeded`, added by task 662 / PR #700) fires the identical full-crawl POST
   and sets `importProgress` to `'importing'`, but never calls `updateStepStatus`.
3. Because `steps` is never re-fetched during the crawl (the 500ms poller only calls
   `loadImportProgress()`, never `loadWorkflowStatus()`), the Import step card stays rendered as
   `status: 'pending'` — showing only `getStepSummary()`'s static "No completed import yet" text,
   with the progress bar, spinner, and "Discovering content..."/"N of M items" copy never appearing
   — for the entire duration of an auto-triggered crawl. It only jumps straight to `'completed'`
   once the poller detects backend completion (`loadImportProgress`'s own
   `if (response.data.status === 'completed') { await updateStepStatus('import', 'completed') }`).
4. This has zero test coverage (no test file exists for `DashboardPage.tsx` at all) and would not
   be caught by any build/typecheck — it's a pure state-desync bug, invisible to static analysis,
   only observable by actually watching the UI during an auto-triggered import and comparing it to
   a manual re-import's visibly identical action.

## Key Concepts

- **Three-slice progress state, one-directional sync**: `importProgress` (backend
  import-progress-table mirror) and `steps` (backend workflow-table mirror) are DIFFERENT backend
  tables read through DIFFERENT endpoints, bridged only by handler-side discipline (every trigger
  handler is expected to update both). Nothing enforces this at the type or architecture level —
  it's a convention three call sites (two manual, and now one auto) each have to remember
  independently.
- **Multi-call handshake, not a single API call**: firing an import isn't "POST full-crawl" — it's
  "mark workflow step in_progress (persist + local), THEN set local importProgress to importing,
  THEN POST full-crawl". A new call site that reimplements the trigger from scratch by reading the
  existing code's *symptom* (the POST call + the local importProgress set) rather than its full
  shape drops the piece that isn't obviously part of "starting an import" — the workflow-step
  bookkeeping.

## Architecture / Mechanism

```
retryImport() / handleReimport()          startImportIfNeeded() [new, task 662]
  await updateStepStatus('import',           (missing — never called)
    'in_progress')             <-- sets steps state + persists to backend
  setImportProgress({status: 'importing'})  setImportProgress({status: 'importing'})
  axios.post(full-crawl)                    axios.post(full-crawl)
```

Rendering gate for the progress bar (`DashboardPage.tsx` ~line 1252):
```jsx
{step.id === 'import' && step.status === 'in_progress' && importProgress.status !== 'error' && (
  /* spinner, "Discovering content...", "%N of M items", progress bar fill */
)}
```
`step` comes from the `steps` array — the ONE piece of state the new handler never touches.

## Implications for Jengo

- When reviewing (or writing) a new trigger for an existing multi-step async operation in this
  file, don't just grep for "what does the existing handler POST to" — grep for every `setXxx`/
  `updateStepStatus`/state-mutation call in a sibling handler and confirm the new one includes
  every one of them, not just the ones that map obviously to "start the operation."
- The general pattern (a new code path reimplements an existing multi-call handshake and drops the
  UI-state-sync call while keeping the actual side-effect call) matches the review checklist's
  SIBLING-SAVE-PATH-SHARES-UNFIXED-BUG / CONTEXT-STATE-BYPASSED-BY-DIRECT-STORAGE-WRITE family —
  worth checking for on any future SEO God DashboardPage diff, and plausibly in any other codebase
  with a similar "local React state + persisted backend state, kept in sync only by handler
  discipline" shape.

## Connections to Existing Knowledge

- [[seo-god-servicecatalogue-naming-collision-and-jobstatus-importprogress-exclusion-list]] —
  same SEO God dashboard `ImportProgress` mechanism, different angle: that doc covers a BACKEND
  sync gotcha (a new Hangfire `JobType` polluting the `ImportProgress` table unless excluded);
  this doc covers a FRONTEND sync gotcha (a new trigger handler never updating the `steps` state
  that gates the progress-bar UI). Together they establish `ImportProgress`/workflow-step state in
  this codebase as a recurring multi-writer sync hazard on both tiers.

## Actionable Takeaways

- Fix filed as a CHANGES REQUESTED review comment on PR #700 (task 662): add
  `await updateStepStatus('import', 'in_progress')` immediately before the `axios.post(full-crawl)`
  call inside `startImportIfNeeded`'s new auto-trigger branch (`DashboardPage.tsx:417-433`),
  mirroring `retryImport`/`handleReimport`.
