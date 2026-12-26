---
name: taskmanager-audit-log-vs-activitylog-split-3397
description: TaskManager has two separate change-logging tables; the sidebar page labeled "Audit log" only reads the narrow one
metadata:
  type: project
---

TaskManager (C:\projects\taskmanager) has two independent, non-overlapping change-logging systems, and the UI conflates them under one label:

- **ActivityLog** — written on every mutation (create/edit/move/assign/comment/attach/delete) via `TaskManager.Api\Services\ActivityLogger.cs`. Read per-task via `GET /api/items/{itemId}/activity` (`WorkItemsController.cs:363`), powering each task's own "History" tab.
- **HandledAction** — written in exactly one place: `TasksController.cs:173-181`, inside `POST /api/items/{id}/transition`, which only fires when a user clicks a default-transition button in the Batch Review flow. Read by `GET /api/audit` (`TasksController.cs:187-196`), which powers the page literally labeled "🗒 Audit log" in the sidebar (`Sidebar.tsx:206` -> `AuditView.tsx`).

**Why: a user reported (task 3397) not seeing their own edits from the past few days in the "Audit log" page. Root cause was not a date-range or query bug — the page structurally only ever shows Batch Review transitions, never normal edits or drag-and-drop moves, because those write to ActivityLog instead. `AuditView.tsx` does its own client-side substring filtering over up to 1000 rows with no server-side date filter at all.**

**How to apply:** Any future TaskManager ticket mentioning "audit log", "history", or "I don't see my changes" — check which of the two systems is actually in play before assuming a query/date bug. The fix direction agreed in 3397's refinement: have the Audit log query also pull ActivityLog entries for the current user, not replace HandledAction. If that fix ships, this split note should be updated (or removed) to reflect the merged behavior.
