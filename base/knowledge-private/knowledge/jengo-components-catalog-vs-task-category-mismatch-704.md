---
title: jengo-components COMPONENTS.md catalog is a pre-seeded plan, not ground truth for a sibling task's target folder
date: 2026-08-25
category: clickup-refinement
status: active
---

## What happened

Refining JengoWork task 704 ("Extract useKeyboardShortcuts to react/layout", part of the
[[jengo-components-extraction-cluster-hard-predecessor-676]] initiative), the repo's own
`COMPONENTS.md` catalog already listed `useKeyboardShortcuts` — under `## react/forms`, not
`## react/layout`. No file had actually been copied into the repo yet (`react/` doesn't exist in
the tree at all); `COMPONENTS.md` was authored as a planning/wishlist document at repo-seed time,
independently of the individual JengoWork tasks that will actually do the copying, and its
category assignments were not cross-checked against those tasks' stated target folders.

Real usage evidence favored the task's stated folder over the catalog's: the hook is consumed by
`MainLayout.tsx` (a layout component, for Cmd+B/Cmd+K), not by any form component, so `react/layout`
is the better fit regardless of which document said what first.

## Why this matters

An agent refining or implementing any `jengo-components` extraction task might reflexively trust
`COMPONENTS.md`'s categorization as authoritative (it reads like a finished catalog, not a draft)
and either silently follow it over the task's own stated target, or treat a mismatch as a task
error worth escalating. Neither is right: the catalog and the task are two independently-authored
documents describing the same not-yet-built future state, and either can be the one that's off.

## What to do instead

1. Don't assume `COMPONENTS.md`'s category is correct just because it's already written down.
2. Check the actual consumer/usage of the component in its source project (which existing
   component does it get used alongside, what does it do) as the tiebreaker.
3. Put a Done-when item requiring `COMPONENTS.md` to be reconciled to wherever the file actually
   lands, rather than silently leaving two entries or a stale category.

## Connections

- [[jengo-components-extraction-cluster-hard-predecessor-676]] — parent cluster doc, spans
  JengoWork list 1 (675-685, 721-724) and list 5 (699-704).
- [[stale-comment-claiming-shared-content-locates-missing-wiring]] — same family: a written
  claim (comment, or here a catalog entry) about code that hasn't caught up with reality yet.
