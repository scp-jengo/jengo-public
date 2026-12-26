# TaskManager 5988: "on sprint end auto-return non-acceptance tasks" is mostly shipped; the real delta reverses 5439

Triage pass 2026-10-20 (prioritize backlog -> scored V5 / E3 / U3 / IC60; the status PUT to `prioritize ready` landed in `schedule backlog`). No code written, no PR.

## What the ticket asks (meeting A8NAKO, 20 Oct, the owner)
"Once the sprint is ended, everything that is not in acceptance should go back to the plan backlog." Plus: show a summary of how many tasks were returned.

## What develop already does (read on origin/develop, <github-org>/taskmanager)
- `SprintLifecycleService.EndAsync` (task 5271): acceptance/done/closed keep their SprintId; already-planned tasks are detached; everything else is moved to the planned lane through the gate stack with `sprintEndReturn: true` (BackwardTransitionMap allows `t == Plan` from any lane, SprintPlanLock exempts it).
- Task 5462: `SprintCarryover.PreSprintLaneName` records the lane; `StartAsync` restores it for a task re-added to the next sprint (gates bypassed, it is a resume).
- Summary already exists: `SprintsView.tsx` `sprintsView.endReportFinished` (completed + returned counts) and `BoardSprintsView.tsx` `sprints.closedNotice`.

## The actual gap
Tasks 5439 (+5901 narrowing) deliberately KEEP a task in busy/review/feedback/testing/deployment lanes when the sprint ends: only `SprintId` is cleared (`IsExecutionLane` / `ForwardExecutionKinds`). So those tasks drop out of the sprint without returning to plan backlog, and `result.Returned` still counts them, so the summary overstates "returned". The test that pins it is `SprintManagementApiTests` (`inFlight` stays in `busy`, task 5439).

## Why it is not a plain bug
5439 came from the owner's own reaction on 13 Oct (meeting QF4L4L: "That's good. No, not bad. I don't know") and its table says mid-flight tasks stay. The 20 Oct quote reverses that. Because 5462 restores the old lane when the task enters the next sprint, returning everything is lossless, which is the argument for following the newer quote. the owner has not confirmed the reversal, hence intent confidence 60.

## Refinement hint
Default: drop the keep-in-place branch (or make it a board setting defaulting to return), update the 5439 test, add review -> end -> plan backlog -> next sprint -> review test, and count only truly moved tasks as returned. Ask the owner for a one-reply confirm.

## Mechanics learned
- Score fields are Fibonacci-snapped server-side (`EstimateScale.Snap`): urgency 4 was stored as 3. Re-read the PUT response, do not quote the number you sent.
- A prioritize-lane dispatch still arrives under the TODO template; the lane text at the top of the prompt is the real instruction (same as 5985/5986, see [[taskmanager-board3-prioritize-lane-status-names-renamed-prioritized-is-now-prioritize-ready-5944]]).
- Sibling tickets from the same meeting: 5987 (add-to-sprint picker, plan backlog only; overlaps the sprint-lock gate 5847) and 5986 (sprint screen redesign, which lists this rule as a business rule).
