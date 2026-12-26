# TaskManager 6021 - board keeps a moved task in the ready lane until refresh (triaged V3/E2/U3/IC82)

Date: 2026-10-20. Board 3 (Jengo Work), meeting A8NAKO ticket. Dispatched under the TODO template while the live status was `prioritize backlog`: treated as a score-first triage (no worktree, no PR, no code).

## Finding (code read of origin/develop, not reproduced in the live UI)
- A task dropped on a ready-type lane is committed by `POST /api/items/{id}/move`, then `TransitionEventService.TryReadyAdvanceAsync` (tasks 5397/5802) hops it to the next phase's backlog lane in the same request. The move endpoint returns no body, and `api.moveItem` is `req<void>`.
- `frontend/src/BoardView.tsx` `onDragEnd` applies an optimistic `setItems`, awaits `moveWithAck`, and calls `reload()` only in the failure branch. `moveSelectedToLane` (bulk) behaves the same on success. So the card stays in the ready lane until the page is refreshed.
- Paths that already reload and so do NOT show it: task-detail lane dropdown (`moveToLane`), workflow-action drop zones (`onDone` -> `reload()`), quick-add, the attention view (polls every 30 s).
- BoardView has no polling at all, so moves made by agents, other people or the 300 s `ReadyLaneSweepBackgroundService` also need a refresh. That is the wider "real time" reading; the ticket body only asks for the person's own move.
- Transcript A8NAKO 07:55 (the owner: "It still stays here, but in reality it is already moved. I can refresh the page") and 08:14 ("a minor thing").

## Triage
V3 / E2 / U3 / IC82. Fix = `await reload()` on the success path of both drag paths plus a test each (BoardView.dropZones.test.tsx already mocks DndContext and `api.moveItem`, so a drop test is cheap). IC not higher because nothing was seen live. Refinement question: add a board poll for other actors' moves? (open, reversible).

## Mechanics seen again
- Scale values (3/2/3) chosen BEFORE the rationale comment, so nothing to correct afterwards ([[taskmanager-score-pass-values-snap-to-fibonacci-scale-write-comment-after-put-5989]]).
- One PUT `{value,effort,urgency,intent_confidence,status:"prioritize ready"}` echoed the scores and landed in `schedule backlog` by itself; IC82 passed the gate (IC75 and IC78 passed earlier, IC74 held).
- Comment list was empty on the pre-POST re-check; post-PUT GET showed exactly my one comment.
