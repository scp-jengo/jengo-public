# TaskManager 6012 - backward move without a comment: the reason gate has a hole at the admin override of an off-map back-step

Date: 2026-10-20. Board 3 (Jengo Work), prioritize pass under the TODO template. Triaged V5/E3/U5/IC72, landed schedule backlog. No code, no worktree, no PR. Rationale comment 30318.

## What the ticket says vs what the code does
Ticket (A8NAKO meeting, 08:13): "if you move it from acceptance or anything back to to-do, of course you need to write a comment". The task being looked at had moved acceptance -> execute backlog; the only 'reason' on that move was an automatic score-hold note ("A human moving the task forward must accept its below threshold scores ...").

Read from origin/develop (not reproduced live):
- `BackwardTransitionMap.CheckMoveAsync` handles three cases: on-map back-step -> reason comment required (the 5274 / PR #305 contract); off-map back-step -> `new MoveCheck(Refusal, null)`, i.e. a refusal with NO comment requirement; edge opened by an exact `TransitionPolicy` row -> `MoveCheck.None`, no comment either.
- The canonical edges are only six; acceptance -> execute backlog is off-map (acceptance goes to planning only), so it is refused with the `backward_transition` 422 and an admin can push it through with `req.Override` (task 5459). In `WorkItemsController.Move` the override branch only logs the audit row; `commentViolation` then falls back to `backwardCheck.CommentViolation`, which is null.
- `GateBlockedDialog.tsx`: for `gate === 'backward_transition'` the dialog shows only the override button (comment says "no scores to fill"); the comment text area exists only for `gate === 'comment'`. So the admin never gets asked for a reason.
- Same `CheckMoveAsync` is called from `ClickUpV2Controller`, `TasksController` and `WorkItemsController`, so one fix covers all move paths.

## Fix shape (not built)
Server: in `CheckMoveAsync`, compute the reason requirement for every governed back-step, including refused and policy-opened edges; make the reason NOT waivable by the same `Override` flag (otherwise the admin who reported the bug can click Move anyway twice). UI: comment field in the backward-transition override step, post the comment, then send the override. Tests in `BackwardMovementApiTests`. Wording from the ticket: "Please explain why this task is being moved back."

## Open points left in the comment
Admin may waive the reason? (assumed no). Exact wording replaces current message? Live DB not checked for a policy row on the acceptance lane. Legacy boards (no v2 marker lane) stay ungoverned by design.

## Related
5274 (back-step map, done), 5459 (admin override, done), 5983 (rejected-from-acceptance visibility, same meeting), 5974 (fire retry drags a task back, automatic, separate path), 5447 (accepted task moved back without a note).

## Correction (2026-10-20, later same day)
The premise above is wrong: board 3 has no `prioritization backlog` marker lane (renamed to `prioritize backlog`, task 5738), so the map never governed it and nothing here was ever reached. See taskmanager-backward-transition-map-inert-on-board3-marker-lane-renamed-6012.md. Fix landed as a typed-phase branch in PR #552.
