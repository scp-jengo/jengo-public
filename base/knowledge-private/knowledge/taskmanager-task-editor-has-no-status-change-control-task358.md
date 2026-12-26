---
title: TaskManager's fullscreen task editor has zero swimlane/status control — only drag-drop or curated BatchReview buttons
source: JengoWork task 358 refinement (board 3, "when im editing a task i always want to see the status/swimlane as a dropdown so i can change it quickly")
type: pattern
date_integrated: 2026-08-10
tags: [taskmanager, jengowork, frontend, task-editor, swimlane, status, refinement]
relevance_to_jengo: Scopes the design for whoever implements task 358 — confirms there is no existing status field to wire up (swimlane IS status) and which of the two existing "move" idioms (drag-drop's full-freedom `moveItem`, BatchReview's curated `transition` buttons) the new dropdown should build on.
---

# TaskManager task editor has no in-place status/swimlane control

## Core Claims

1. `frontend/src/TaskEditor.tsx` (`C:\projects\taskmanager`, repo `<github-org>/taskmanager`,
   branch `main`) — the fullscreen editor built for task 48
   (see [[taskmanager-fullscreen-task-editor-lane-scoped-not-batch]]) — shows the task's
   current lane only as read-only header text (`lane.name`/`lane.color`, lines 166-169).
   Its `save()` PATCH body never includes a swimlane field. There is no dropdown, button,
   or any other in-editor control to change which swimlane a task is in.
2. This app has no separate "status" field on a task at all —
   `TaskManager.Api/Models/Entities.cs` gives `WorkItem` only `SwimlaneId`/`Swimlane`.
   `ClickUpV2Controller.cs`'s own comment states it plainly: "swimlanes are the list's
   statuses" — the ClickUp-compat layer maps `Swimlane.Name` straight onto ClickUp's
   `status` field. So a "status/swimlane dropdown" ask is one field, not two.
3. Today there are exactly two ways to change a task's swimlane, and both are outside the
   task editor: (a) drag-and-drop on the board (`BoardView.tsx` `onDragEnd` →
   `api.moveItem(id, swimlaneId, position)` → `POST /api/items/{id}/move`, full freedom —
   any lane), and (b) one-click "default transition" buttons, but only inside the separate
   Batch Review flow (`BatchReview.tsx` lines 232-242 → `api.transition(id, toSwimlaneId)`
   → `POST /api/items/{id}/transition`), populated from each swimlane's admin-curated
   `DefaultTransitionsJson` subset — not the full swimlane list.
4. `TaskEditor` currently only receives the task's *own* lane and that lane's item list
   (`itemsByLane`-scoped, per the task-48 pattern) — it has no reference to the board's
   full swimlane array. Implementing a real dropdown (not a curated-subset button row)
   requires threading the board's full `Swimlane[]` (already loaded in `BoardView` via
   `api.swimlanes(board.id)`) down as a new prop.

## Implications for Jengo

- The right building block for task 358 is `api.moveItem`, not `api.transition` —
  a dropdown implies "any swimlane", matching drag-drop's freedom, not BatchReview's
  admin-curated subset.
- When the active task's swimlane changes, it leaves the `items` array `TaskEditor` was
  handed (same closure-staleness family covered in the task-48 doc) — reuse the existing
  `remove()` pattern (select a sibling in the remaining list, or close if now empty)
  rather than inventing new navigation-after-mutation logic.
- General pattern for this repo: any future "change X across the board's fixed vocabulary
  from inside the editor" ask needs the full vocabulary list threaded down as a prop —
  `TaskEditor` was deliberately built lane-scoped (task 48), so it under-fetches on
  purpose; don't assume it already has what a new control needs.

## Connections to Existing Knowledge

- [[taskmanager-fullscreen-task-editor-lane-scoped-not-batch]] — created `TaskEditor.tsx`
  and the ref-keyed population-effect pattern this ticket's implementer must preserve.
- [[taskmanager-batchreview-completion-gap-and-modal-convention]] — documents the two
  overlay conventions and BatchReview's curated-transition-button idiom referenced above.
