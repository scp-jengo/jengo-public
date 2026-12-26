# TaskManager 6258: a stale-`dispatched` sweep only helps if re-dispatched handlers can report (reproduced live on the refinement run itself)

**Task:** JengoWork 6258 "schedule/refinement backlogs not auto-processed" (board 3, meeting V14X8E), refinement pass 2026-10-22, handler for `schedule ready -> refinement backlog`.

## What the refinement found (verified against origin/develop 48ffd8af)

- `StateHandlerRetryBackgroundService` retries `busy` runs only while `QueuedUtc >= now - StateHandlers:BusyRetryWindowHours` (24 h), and `ReclassifyLegacyBusyRunsAsync` (once per process start) uses the same filter plus `Attempt >= max`. A run that burned its 3 attempts on 503 "No capacity" before the `busy` kind existed (task 6013) and is now older than 24 h is never looked at again.
- `RetryHandlerRunAsync` returns `NotRetryable` for anything but `failed` / `queued`, and nothing ever ages out a `dispatched` run. A handler session that ran but could not call `report_handler_outcome` leaves the run `dispatched` for good (16 refinement + 13 schedule cards on 2026-10-22).
- The existing test `ABusyRefusal_isNoLongerRetried_afterTheBusyWindow` pins the old window behaviour; a fix has to rewrite it, not just add tests.
- Liveness oracle for a safe stale sweep already exists: `AgentDispatchService.GetRunStatusAsync(taskId)` (GET jengo-agi `/api/tasks/{id}/runs`, `Running` derived from `summary.outcome == "running"`). Unreachable or running -> leave the run alone.
- `PriorityScore.Compute(WorkItem)` (Value x Urgency / Effort^2) is the existing ordering helper.

## The trap worth remembering

Fixing only the sweep makes things worse if the stuck-`dispatched` cause is upstream. The refinement session for 6258 itself was started with only an agent run id (`run-...`) in its prompt, `report_handler_outcome` answered 404 for it, and `get_task_activity` had no `dispatched` event carrying an `sh-` correlation id (task 5958 was marked done at 15:18Z the same day). So the exact failure the task describes recreated itself on the run that was refining it. A sweep that re-dispatches such runs burns up to two extra sessions per card and repeats the work. The refined description therefore puts a real-executor reporting check (scratch board, one card, confirm `dispatched` event + `completed` run) in How to test, before the sweep is enabled in production.

## Reuse

- When refining "X never drains" tasks, read the retry/sweep service AND the entity status table before accepting a root cause; look for tests that pin the current (wrong) behaviour.
- Bound new retry paths with a per-sweep cap and priority order instead of a one-off manual re-fire; the executor's own 503 stays the hard slot limit.
- Fallback when `report_handler_outcome` 404s and no `sh-` id exists: post the outcome as a task comment, say the report failed, and leave the task in its lane for a human move (do not move it yourself).

Related: [Handler dispatch prompt carries no correlation id (5958)], [Bug: schedule backlog automation not working (6013)], task 5528 on the Jengo AGI board (queue instead of 503).
