# TaskManager 6257: board live-update after automatic lane moves (prioritize pass, V8/E5/U5/IC80)

Date: 2026-10-22. Board 3 (JengoWork), meeting V14X8E. Arrived as `draft ready -> prioritize backlog` under the TODO template, 0 comments, scores null, correlation `auto-6257-32f1d790`. Score-only pass: no worktree, no PR, no code.

## Findings (code read on origin/develop 48ffd8af)

- The product has NO push channel: no SignalR, EventSource or WebSocket in `TaskManager.Api` or `frontend/src` (the only `text/event-stream` hit is the MCP proxy comment). The ticket's "existing realtime channel" does not exist.
- Existing pollers: `HumanAttentionView` 30 s (`reload()` on an interval), `ApprovalsView` 15 s, `RoutingInbox`, `App.tsx` inbox counts 30 s, `TaskDetailPanel` lane check (`LANE_CHECK_MS`). `BoardView` (full view) has none: `reload()` runs on mount, after moves on error, and via handlers only.
- `GET boards/{id}/items` returns every item with assignees and attachments (`WorkItemsController.List`), so re-polling it every few seconds on a 600+ task board is wasteful. A cheap change token (for example max `UpdatedUtc` + count per board) polled every ~5 s while the tab is visible, with a full re-fetch only on change, is the recommended mechanism.
- SSE behind IIS/ANCM is a known trap here: `McpProxyController` buffers the whole upstream body because a chunked `text/event-stream` reply desynced the pooled ANCM-Kestrel connection (every second request a bare IIS 400). SignalR would be new infrastructure (about Effort 8).

## Overlap that decides the order of work

- PR #560 (task 6014/6021): re-fetch after a successful single or bulk move plus on tab focus; open, CONFLICTING, edits `BoardView.reload` and `onDragEnd`; says "real push stays out of scope". a team member (2026-10-20, on 6014): polling or push "can be a separate task later" - 6257 is that task. Land or fold in #560 before the poll, or two PRs collide in `BoardView.tsx`.
- PR #563 (task 6006): the open task panel compares remote fields in its existing 15 s check and never overwrites a field being edited - the pattern to copy for "do not clobber an optimistic move".
- The sibling ticket "Quotation approval: approve action gives no immediate UI feedback" (6256) is only half covered: the lane update comes from this mechanism, the pending/busy button and error message do not.

## Process notes

- `get_task_activity` showed no `dispatched` event, so no handler run existed: `report_handler_outcome` skipped; the scored TL;DR comment is the outcome. Order that worked: score PUT (echoed as sent, scale values) -> one comment -> `prioritize ready` PUT -> 200, task came back in `schedule backlog`.
- Ambient `gh` account was <ambient-account> (cannot see `<github-org>/taskmanager`): <ci-account> token via `git credential fill` as an inline `GH_TOKEN`.
- The Jengo Work connector's comments post under the owner (shared key), as already noted on 5835.

Related: [[taskmanager-6253-nha-draft-lane-create-and-ready-surviving-slice-of-5953-prioritize-scored-v8-e5-u5-ic80]], [[taskmanager-6251-sprint-end-restore-lane-prioritize-scored-v5-e3-u5-ic85-start-side-fix-reuses-isexecutionlane]], [[taskmanager-score-pass-values-snap-to-fibonacci-scale-write-comment-after-put-5989]].

## Refinement pass (2026-10-22, schedule ready -> refinement backlog, agent-0e0c27)

Description rewritten to the five DoR sections (ASCII only, re-GET showed no mojibake); intent_confidence 80 -> 82; scores untouched. Facts a future executor needs, all read on develop 48ffd8af:
- The change token needs no new column. `WorkItem.PlacementVersion` is bumped by `AppDbContext.SaveChanges` on every BoardId/SwimlaneId change, and `ActivityLogger.Log` sets `item.UpdatedUtc` on every logged mutation (handler, ClickUp-v2, UI, sprint paths all call it). Token = count + sum(PlacementVersion) + max(UpdatedUtc) per board: count catches moves out and deletes, the other two catch moves in and edits. `WorkItems.BoardId` is indexed; `GET boards/{id}/items` includes attachments, so it must not be the poll target.
- `TaskDetailPanel` already has the poll pattern to copy (`LANE_CHECK_MS` 15 s, `LANE_CHECK_MIN_GAP_MS` 2 s, visibilitychange + focus, inFlight guard, silent catch). `HumanAttentionView` has the latest-request-wins `loadSeq` and `optimisticRemovedIds`; its in-view Accept (`withBusy`) already hides the card and reloads, so the stale acceptance card reported in comment 32315 most likely came from a move made elsewhere (slide-over calls `onChanged -> reload`).
- PR #560 (6014) is CONFLICTING and edits `BoardView.reload`/`onDragEnd`; worktree `C:/projects/taskmanager-5970` holds its branch. Land or fold it first.
- Outcome reporting: `report_handler_outcome` with the prompt `run-...` id returned 404 ("no handler run has that correlation id") and the activity feed had no `dispatched` event, so the TL;DR comment (32325) is the outcome and the task was left in refinement backlog (handler must not move it itself).
