---
title: TaskManager cross-board move logs its ActivityLog row under the destination board, not the source
source: task 626 (taskmanager, board 3, PR #11), review session, 2026-08-25
type: discovery
date_integrated: 2026-08-25
tags: [taskmanager, activity-log, analytics, cross-container-move, code-review-pattern]
relevance_to_jengo: narrows a review pattern already in the dispatch prompt (SYNC-ROUTE-SETS-BUT-NEVER-CLEARS / analytics-visibility checks) to a specific, currently-non-blocking gap in taskmanager's own ActivityLog schema
---

# TaskManager cross-board move: ActivityLog.BoardId ends up as the destination board

## Core Claims
1. `WorkItemsController.MoveToBoard` (task 626, PR #11) mutates `item.BoardId = req.BoardId` (the target board) BEFORE calling `ActivityLogger.Log(...)`, which reads `BoardId = item.BoardId` off the now-already-mutated item. The resulting "Moved" ActivityLog row is permanently attributed to the DESTINATION board.
2. `AnalyticsController.Filtered` (task 546's team-activity dashboard) filters by `a.BoardId == boardId` for a per-board view, and separately restricts every query to `accessible.Contains(a.BoardId)` — a user with access to the SOURCE board only (not the destination) never sees this event at all, in any analytics view, even though the task visibly left their board.
3. The task's own item-level History tab (`GET /api/items/{itemId}/activity`, task 477) is unaffected — it's keyed by `WorkItemId`, not `BoardId`, so the move always shows up there for anyone who still has access to wherever the task currently lives.

## Key Concepts
- **ActivityLog has exactly one `BoardId` column** — a single foreign key cannot represent "this event concerns two boards" cleanly. Every other action this table logs (create/edit/assign/delete/lane-move) genuinely has one board, so this was never a problem until a cross-board move was introduced.
- The order-of-operations bug is easy to introduce by accident: `Move()` (same-board lane move) calls `ActivityLogger.Log` BEFORE mutating `item.SwimlaneId`, which happens to not matter there since `BoardId` never changes in that action. Copying that ordering convention into a NEW action that mutates `BoardId` itself silently picks a side (destination) without anyone deciding to.

## Implications for Jengo
- This was reviewed and NOT flagged as a blocking CHANGES REQUESTED finding on task 626/PR #11 — the task's own explicit Done-when only requires "an activity-log entry records the move (board X -> board Y)," which is satisfied (the row exists, with `Detail` carrying both board names); it says nothing about which board's own analytics dashboard must surface it. This is the same proportionality call as the DUAL-SYSTEM-SETTINGS-TOGGLE-ORPHANED / MODULAR-CHECKER-SHARED-FIELD-UNCONSUMED review checks already in the dispatch prompt: narrow, non-blocking completeness gaps get named as a follow-up, not blocked on.
- **If a future task touches `AnalyticsController` or asks for "board activity should reflect everything that happened to this board, including tasks that left,"** this is the concrete gap to fix: either log the move under the SOURCE board (arguably more natural — "this board had something happen to it: an item left") or add a second nullable `OtherBoardId` column so both sides can query the same row.
- Generalizes beyond this repo: any audit-log design with a single-FK-per-row schema needs an explicit decision about which side of a two-party transition (move, transfer, reassignment) owns the log row — worth checking for on any future review of a similar cross-container move feature, not just in taskmanager.

## Connections to Existing Knowledge
- Sibling pattern to the review-protocol's own `SYNC-ROUTE-SETS-BUT-NEVER-CLEARS` and `DUAL-SYSTEM-SETTINGS-TOGGLE-ORPHANED` checks (both in the JengoWork review dispatch prompt) — same shape (a secondary consumer silently loses visibility into a otherwise-correct primary action), different mechanism (FK attribution vs. missing clear branch / disconnected settings store).
- `taskmanager-move-task-different-board-626-pr11-review.md` (this session's own implementer-side memory) — the DevUser/agent-IsAdmin testing gotchas from writing this PR's own integration tests.

## Actionable Takeaways
- When reviewing (or building) any "move entity between two parent containers" feature that also writes to a shared, single-FK audit/activity log table, explicitly ask "which parent does this row belong to, and does a consumer filter by that FK to scope visibility?" before assuming the natural implementation (attribute to wherever the entity ends up) is neutral.
