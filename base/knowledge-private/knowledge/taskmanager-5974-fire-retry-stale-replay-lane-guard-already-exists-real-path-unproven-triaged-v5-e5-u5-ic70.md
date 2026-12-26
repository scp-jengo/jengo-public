# TaskManager 5974: stale fire retry - the "task left the lane" guard already exists, the real replay path is unproven

Date: 2026-10-20. Dispatch: todo template, but live status was `prioritize backlog` (score-first triage lane).
Scored V5 / E5 / U5 / IC70, one rationale comment, status PUT `prioritize ready` cascaded to `schedule backlog`, no hold.
Nothing implemented, so no implementation_confidence.

## What the ticket claims
The automatic fire retry (task 5524) replayed a fire for a task that had already moved on (accepted, merged, parked in
`execute input`) and dragged it to `execute backlog`; an agent was dispatched for nothing. It had happened once before.

## What the code on origin/develop (73fd6199) actually does
- `TransitionEventService.RetryAsync` (shared by the manual `POST /api/boards/{boardId}/trigger-log/{logId}/retry` and the sweep)
  already refuses when `item.SwimlaneId != log.ToSwimlaneId` ("the task has left the lane this handler was queued for") and when
  a newer fire row exists for the same (task, lane). That guard landed 2026-10-13 (4486), before the 5524 sweep existed.
- `TransitionFireRetryBackgroundService.RunOnceAsync` repeats the lane check in its candidate query (`w.SwimlaneId == l.ToSwimlaneId`,
  lane still `Automated`) and stops at `Attempt < maxAttempts` (5 fires total). A file_conflict refusal from jengo-agi is a 503
  (`RefuseDispatch`), logged `refused_capacity`, so it IS chased - but only up to attempt 5.
- `StateHandlerRetryBackgroundService` (4681, handler-run rows) has its own `item.SwimlaneId != run.SwimlaneId` check and reuses
  the original actor name, so the actor "Automatic fire retry" can only come from the 5524 sweep.
- Missing today: any check on `human_acceptance`, on input-type lanes, or on workflow state; no `superseded` outcome.

## So
A fire that failed 5 times cannot be re-fired by the sweep, and a task parked in `execute input` fails the lane guard. The incident
as written does not reproduce from a code read. The replay must have come through a path the description does not name (a lane
re-entry, the 5848 on-demand dispatch, a deploy running an older build, or jengo-agi re-posting the contract). Refinement must
reproduce from the trigger-log rows and transition history of the blockers task BEFORE coding; the defence-in-depth guards
(human_acceptance, input lane, `superseded` row) are cheap either way.

## Reuse
When a bug report says "X has no check", grep `git grep origin/develop` for the check before scoring: here half of the Done-when
list already existed, and the effort estimate and the intent confidence both depend on that. Board 3 value/effort snap to a Fibonacci
scale (a value of 6 came back as 5). `prioritize ready` is the "prioritized" lane and drains straight to `schedule backlog`.
