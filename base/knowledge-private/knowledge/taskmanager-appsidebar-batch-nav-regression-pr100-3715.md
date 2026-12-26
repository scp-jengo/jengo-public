---
name: taskmanager-appsidebar-batch-nav-regression-pr100-3715
description: TaskManager PR #100 sidebar rewrite silently dropped the 'tasks' nav entry, making the fully-functional Batch Review feature unreachable
metadata:
  type: knowledge
---

Task 3715 (JengoWork board 6) reported "go through tasks in batch" missing from Jengo Work.
Root cause: commit 6df196b / PR #100 ("Jengo Work UX overhaul", merged 2026-09-14) replaced
`frontend/src/Sidebar.tsx` with a new `frontend/src/AppSidebar.tsx` (650 lines, shadcn-based)
in `App.tsx` (~line 353-364), but never carried over the `'tasks'` view nav entry or the
`storedBatch`/`onReopenBatch` batch-resume props.

The feature itself was never touched: `TasksView.tsx` (~line 39-56, "Start review batch (N)"
button), `BatchReview.tsx` (Previous/Next overlay + progress counter), and `batch.ts`
(localStorage-backed `ReviewBatch`) are all still fully intact on `develop`. There is simply no
UI path left that sets `view` to `'tasks'` — the screen renders fine if you could reach it, you
just can't. The old `Sidebar.tsx` is still in the repo (dead code, no longer imported) with a
working reference implementation of both the nav item and the resume button at lines 348-369.

**Pattern**: a full nav/sidebar *component replacement* PR is a systemic regression risk class
distinct from an ordinary feature removal — the old component's full view list has to be
manually re-derived and diffed against the new component's nav items, because nothing errors
when a view becomes unreachable; it just silently stops rendering. `grep`-diffing
`onSelectView('...')` call sites between the old and new sidebar files (or listing every
`view === 'X' && <...>` branch in the parent and checking each has a live nav entry) would have
caught this at PR-review time.

This generalizes the wiring-gap pattern already seen in [[a client-change-create-new-entitytype-opt-in-wiring-gap]]
and [[stale-comment-claiming-shared-content-locates-missing-wiring]]: a working code path with no
live entry point reads to an end user exactly like a deleted feature, and to a shallow code
search like nothing is wrong (the feature's own files still grep clean).

**How to apply**: when refining or reviewing any "feature X disappeared" backlog ticket, check
whether X's implementation files still exist and are wired to their immediate caller before
assuming the feature was actually removed — search one layer up (the nav/router/parent component)
for a dropped entry point first. When reviewing a nav/sidebar/menu *replacement* PR specifically,
enumerate every view the old component could reach and confirm the new one still reaches all of
them, not just spot-check the views the PR's own description calls out.
