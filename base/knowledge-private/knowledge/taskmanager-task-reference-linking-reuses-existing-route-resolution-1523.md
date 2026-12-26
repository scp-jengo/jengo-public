---
title: TaskManager task-to-task reference linking can reuse existing route resolution with zero new backend/routing code
task: 1523 (refinement)
date: 2026-09-05
repo: taskmanager (<github-org>/taskmanager)
---

## Context

Task 1523 asks for bare mentions of other tasks (e.g. `#1420` in a description or comment)
to render as clickable links. Investigated whether this overlaps with task 1033 ("Make links
in task descriptions and comments always clickable and open in a new tab") — it does not.
1033 (status `done`, merged into `origin/main` as PR #34, commit `031f7db`) only auto-links
**real URLs** (bare or `[text](url)` Markdown) via `@tiptap/extension-link`'s explicit
`LINK_OPTIONS` config in `frontend/src/MarkdownEditor.tsx`. It has zero awareness of
task-number syntax — `#1420` as plain text is untouched by it.

## The reusable insight

TaskManager already has everything needed to resolve a bare task number into a working
link, with no new backend endpoint and no new in-app navigation code:

1. **Backend:** `GET /api/tasks/{id}` (`TaskManager.Api/Controllers/TasksController.cs:111`,
   `Detail` action) already returns both `PublicId` (the task's own opaque ref) and
   `Board.PublicId` in one call — exactly the two identifiers needed to build a task URL,
   including for a task on a **different board** than the one currently open.
2. **Frontend routing:** `frontend/src/App.tsx`'s `parseRoute()`/`matchesRef()` already
   resolve `/board/{boardRef}/task/{taskRef}` where each ref can be either the opaque
   PublicId or the legacy numeric id — this already runs once on initial page load via
   `initialTaskRef`.
3. **The trick:** because (2) already does full board+task resolution on load, a
   task-reference link does NOT need new in-app "switch board + open task" logic at all —
   just render a plain `<a target="_blank" href="/board/{boardPublicId}/task/{taskPublicId}">`
   (same new-tab convention 1033 already established for real URLs). A fresh tab boots a new
   App instance that resolves the route itself. Building genuine in-SPA navigation (replacing
   `setActiveBoard`/`initialTaskRef`'s one-shot-on-load design with a live "jump to this task
   now" path) would have been the expensive part of this feature — reusing full navigation
   instead skips it entirely.

## Reuse

Any future TaskManager feature that needs to "link to task N from inside rendered content"
(e.g. a future `@mention`-style feature, or a "related tasks" panel) can follow the same
recipe: resolve via `GET /api/tasks/{id}`, build the `/board/{a}/task/{b}` href, open in a
new tab. Don't reach for new routing/state-management work unless the ask specifically
requires staying in the current tab.

See also [[taskmanager-tiptap-link-explicit-config-readonly-editable-1033]] and
[[taskmanager-ambient-checkout-stale-on-main-behind-develop-1452]] (confirmed again this
session — `origin/main` had 1033's merge; the ambient un-fetched local checkout did not).
