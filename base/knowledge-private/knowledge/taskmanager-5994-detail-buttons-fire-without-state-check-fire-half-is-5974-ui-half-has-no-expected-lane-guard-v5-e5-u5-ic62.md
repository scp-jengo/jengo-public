# TaskManager 5994: detail-screen buttons act without checking current state - triaged V5 / E5 / U5 / IC62

Date: 2026-10-20. Board 3 (Jengo Work), prioritize-backlog handler pass (arrived under the TODO template; live status
was `prioritize backlog`, so the lane text won). No code written, no PR.

## What the ticket is really two things
- "Fire ... the old fire without checking where the task is now" = the automatic fire retry (task 5524). That is already
  ticket 5974 (v5 e5 u5 ic70, schedule backlog): the retry replays a stale fire and drags a task back into a lane.
  The task itself was created by that retry ("Moved by: Automatic fire retry (task 5524)" in the transition context).
- "Buttons in this detail screen also need to be solved" = the UI half, not covered by 5974.
- "Ready transition works correctly" has no named task. Overlaps 5970 (ready lane drains to next backlog but the board
  keeps showing the card until refresh), 5802 and 5510.

## What the code showed (develop, read only)
- Manual Retry is guarded server-side: `TransitionEventService.RetryAsync` refuses when `item.SwimlaneId != log.ToSwimlaneId`
  or a newer fire exists; `StateHandlersController.Retry` answers 409 `TaskLeftState`. The panel (`TaskDetailPanel.tsx`
  `retryHandler`) only sends the log id and shows the 409 text after the click; it never sends an expected lane.
- `POST /api/tasks/{id}/dispatch` (Start Jengo) reads the CURRENT lane server-side, so it cannot act on a stale lane, but the
  button label/enabled state comes from a panel snapshot loaded once.
- Not read: Approve/Reject hold, Skip to done, Reopen, lane moves. No `expectedLane` / concurrency parameter exists anywhere
  in the controllers or `api.ts` (grep), which ties to `taskmanager-board-move-race-no-concurrency-token-3961.md`:
  WorkItem has no concurrency token either, so a stale panel and a concurrent move cannot be told apart by the server.

## Suggested split for refinement (a human should confirm)
Retry guard stays in 5974; this ticket = one shared "is the panel still current" check (expected lane on action requests,
409 -> refetch + disabled state); the ready check folds into 5970 or stays as a verification item.

## Traps re-confirmed
- Server snaps scores to its own scale: sent value 6 / urgency 6, stored 5 / 5 (effort 5 and intent_confidence 62 kept).
  Write what you intend to say in the comment AFTER the read-back, not before.
- `PUT status=prioritized` -> HTTP 400 `status 'prioritized' does not exist on this list` (see
  `taskmanager-board3-prioritize-lane-status-names-renamed-prioritized-is-now-prioritize-ready-5944.md`). `prioritize ready`
  works and cascades to `schedule backlog`; intent_confidence 62 (< 80) left NO advance hold, so a comment promising a
  human check "on the hold" was wrong and needed a correction comment. Do not promise a hold; check `advance_hold_stage`
  on the PUT response first.
