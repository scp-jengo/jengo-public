---
title: TaskManager's fullscreen editor pattern (BatchReview) can be reused per-swimlane without touching ReviewBatch
source: JengoWork task 48 refinement (board 3, "fullscreen edit like review screen, but current lane on the left")
type: pattern
date_integrated: 2026-08-09
tags: [taskmanager, jengowork, frontend, batch-review, task-modal, refinement]
relevance_to_jengo: Resolves a real design fork for the TODO-dispatch agent that will implement task 48 — whether the new fullscreen single-lane editor should be built on top of `ReviewBatch`/`batch.ts` or be a separate lane-scoped flow. It's the latter; recorded so the implementer doesn't re-derive it.
---

# TaskManager fullscreen task editor should be lane-scoped, not a `ReviewBatch`

## Core Claims

1. `frontend/src/TaskModal.tsx` (`C:\projects\taskmanager`, repo `<github-org>/taskmanager`,
   branch `main`) is today's only way to edit a task from a board — a small centered
   `.modal-backdrop.in-pane` popup, opened from `BoardView.tsx`'s `Card onClick`. It has no
   navigation between tasks at all.
2. `frontend/src/BatchReview.tsx` is a *different*, fullscreen (`.batch-overlay`, fills
   `.main-pane`, the app's project-tree `Sidebar` stays visible) editor with Previous/Next,
   used only for the "Start review batch" flow (`TasksView.tsx`). Its navigation is driven
   by `ReviewBatch` (`batch.ts`), a `localStorage`-persisted, arbitrarily-curated list of
   task ids (`itemIds`) with a separate `handledIds`/`index` — populated from a filtered,
   possibly cross-swimlane/cross-board query, capped at 500.
3. Task 48 asks for a *third* variant: opening a task from a board should use BatchReview's
   fullscreen layout, but Previous/Next must step through the tasks in the SAME swimlane the
   opened task belongs to (board order) — not a `ReviewBatch`. This does NOT need `batch.ts`
   at all: `BoardView.tsx` already computes exactly this list as `itemsByLane` (a
   `Map<swimlaneId, WorkItem[]>`, sorted by `position`, same order the board cards render in).
   The new editor is a plain per-lane list state, sibling to `ReviewBatch`, not built on it.
4. The "current lane on the left" ask (a clickable list of just that lane's cards, so you can
   jump directly instead of stepping one at a time) has no existing UI precedent in this repo
   — `BatchReview` has no left column of any kind. It's a new small component, most naturally
   a condensed version of `BoardView.tsx`'s existing `Card` rendering (title, priority badge,
   avatars) reused as a vertical list instead of a lane column.

## Implications for Jengo

- When implementing task 48: replace `TaskModal` usage in `BoardView.tsx`'s card `onClick`
  with the new component; keep `TaskModal` itself and `BatchReview`/`batch.ts` untouched —
  three separate task-viewing surfaces can coexist without one absorbing another.
- Don't wire the new left-lane list or Previous/Next through `saveBatch`/`loadBatch` — doing
  so would make ordinary task edits leak into the review-batch localStorage state and confuse
  the "Batch (x/y)" resume button in `Sidebar.tsx`.
- General pattern for this repo: a fullscreen "editor with navigation" shape now has two
  independent data sources (`ReviewBatch` for curated cross-lane review, `itemsByLane` for
  in-place lane browsing) sharing the same visual convention (`.batch-overlay`) but not the
  same state — future tickets asking for "another way to page through tasks" should default
  to a new plain list, not extending `ReviewBatch`'s shape.

## Connections to Existing Knowledge

- `taskmanager-batchreview-completion-gap-and-modal-convention.md` — documents this repo's
  two established overlay conventions (`.modal-backdrop`/`.in-pane` for small dialogs vs.
  `.batch-overlay` for fullscreen-in-main-pane); this doc adds the third-consumer case for
  the fullscreen convention.
- `taskmanager-github-repo-exists-<github-org>-869e-task39.md` — repo location, `gh auth`
  recovery pattern (`unset GH_TOKEN GITHUB_TOKEN && gh auth switch -u <ci-account> && gh auth
  setup-git`), commit-direct-to-`main` convention — all re-confirmed working during this
  refinement session.

## Outcome (implementation, same day)

Implemented exactly as scoped above: `TaskModal.tsx` deleted, replaced by
`frontend/src/TaskEditor.tsx` wired from `BoardView.tsx`'s `Card onClick`. `BoardView`
now tracks `openItemId` (a bare number) instead of the whole `WorkItem`, and derives
`openItem`/`openLane`/`openLaneItems` from live `items`/`lanes` state + the existing
`itemsByLane` map every render — so the editor never needs its own copy of board data,
and any edit/move/delete made elsewhere is picked up automatically. Left column is a
condensed version of `BoardView`'s `Card` (title, priority badge, score badge, avatars),
rendered as a plain list, `onSelect(id)` swaps the active id with no batch/localStorage
interaction of any kind — confirmed correct with a real Playwright run (see below).

**New gotcha found during implementation, not anticipated by the refinement analysis
above**: `TaskModal` could safely seed its editable fields once via `useState(item.title)`
etc. at mount, because it only ever showed one task per mount (open → edit → close →
unmount). The new editor stays mounted across Previous/Next/left-column navigation, so
field population has to be a reactive effect keyed on the active id instead. The naive
version of that effect — `useEffect(() => { setTitle(item.title); ... }, [item.id])`
where `item = items.find(i => i.id === activeId)` — reads clean but is a live bug: `Save`,
`toggleAssignee`, and `uploadFiles` all call the same `onChanged` prop, which refetches
`items` in `BoardView` and hands the editor a brand-new `items` array (new object
references, same ids). If the population effect's dependency array includes `item` (or
anything derived from the fresh `items` array) rather than just the primitive `activeId`,
every one of those actions re-runs the effect and **overwrites whatever the user is still
mid-typing in the title/description field with the last-saved value** — e.g. toggle an
assignee chip while a title edit is unsaved, and the title snaps back. Fix: look the
active item up through a `useRef` that's reassigned every render (`itemsRef.current =
items`, no dependency), and key the population `useEffect` on `activeId` alone — refs are
exempt from `react-hooks/exhaustive-deps`, so this satisfies the lint rule cleanly too
(the naive version drew an `exhaustive-deps` warning listing every `item.*` field, which is
what surfaced the bug in code review before it shipped). General rule for this codebase (and
any React list-editor with the same shape): **when converting a "seed via useState at mount"
popup into a "stays mounted, id-driven Previous/Next" editor, any effect that repopulates
form fields from a locally-held list (not a fresh per-id server fetch) must be keyed on the
id alone via a ref-read, never on the list/item object itself** — `BatchReview.tsx` never hit
this because its `loadDetail` re-fetches from the server per id (no local-list closure to go
stale), which is why this bug is new to this specific editor's data source, not a BatchReview
regression risk.

Verified: `dotnet build` clean, `tsc -b && vite build` clean, oxlint clean (only the
pre-existing `avatar.tsx` warning). Real Playwright (Python, already installed — see
`headless-orchestration-no-browser-mcp-transient-playwright-install.md` point 13 and
`taskmanager-local-dev-bypass-auth-playwright-verification.md`) run against an isolated
local `dotnet run` instance (own port 5299, own fresh sqlite db, dev-bypass auth) across
three scripts: open-on-click + left-column-scoped-to-3-tasks + Previous/Next end-states +
card-click-swap + save-persists-and-stays-open + delete-to-sibling + delete-to-empty-closes
+ comment round-trip + the unsaved-edit-survives-reload fix above, all passing; a second
script confirmed the `/board/{id}/task/{itemId}` deep link opens straight into the new
editor; a third re-ran the core flow after merging in a same-day sibling commit (task 47,
quick-add sentence-splitting) that landed on `origin/main` mid-session and touched the same
two files (`BoardView.tsx`, `AGENT_PROGRESS.md`) — one real conflict (the `onOpen`/`onAdd`
wiring in the `Lane` JSX), resolved by keeping this session's id-based `onOpen` together with
task 47's `onAdd(title, description)` signature; confirmed the merged quick-add split still
works and its multi-sentence description renders correctly inside the new editor's
description field. No console errors in any run. Commit `74c6b8f` + merge commit `0ca456c`,
pushed straight to `main` per the established convention.
