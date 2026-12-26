# JengoWork automated lanes stall: capacity refusals burn all 3 dispatch retries (task 6013)

Date: 2026-10-20. Board 3 (Jengo Work), triaged V8/E5/U8/IC70, comment 30351, landed in schedule backlog.

## Symptom
the owner (A8NAKO) and a team member (4OBHWB) both reported that schedule backlog and refinement backlog "do not work": tasks pile up and people move them by hand. Looks like "automation is off". It is not.

## What the data shows (GET /api/boards/3/handler-runs, 50 rows)
- refinement backlog: 34 runs, 30 failed `dispatch` with HTTP 503 `no_capacity` ("max concurrent agents reached", activeSlots=8/8, genuinelyActiveAgents=9), 1 invalid JSON body. 38 tasks sit in the lane.
- schedule backlog: 16 runs, 9 `dispatched` (never reported), 4 failed (3 `already_running`, 1 `no_capacity`), 2 superseded by manual moves.
- `GET /api/boards/3/swimlanes`: schedule/quotation/prioritize backlog `automated: true`; refinement backlog `automated: false` but `executionMode: automatic` (inconsistent, intent unknown); plan backlog is human.

## Root causes (three, stacked)
1. **Retry budget burned by capacity refusals.** `StateHandlerRetryBackgroundService` retries only `Failed`+`Dispatch` runs at `RetryBackoffSeconds (60) x attempt`, `MaxDispatchAttempts` default 3. A 503 no_capacity uses an attempt like any other, so all 3 are gone in ~3 minutes while the 8 agent slots stay full for much longer. The run then stays failed and nothing re-queues the task (no sweep).
2. **Outcome never filed** for runs that do dispatch: task 5958 (handler session sees an audit id, not the run correlation id; report_handler_outcome returns 404). Every run ends `dispatched 3/3` then `superseded` when a human moves the task.
3. **`already_running` race (likely):** "Ready lane auto-advance" dispatches the schedule handler the moment a prioritize session's PUT lands the task in schedule backlog, while that same session is still running (seen on 6026, 6030, 6034).

## How to apply
- Before saying "lane X automation is broken", read `handler-runs` grouped by (swimlaneName, status, failureKind) and the `reason` inside `statusDetail`; the lane config is usually fine.
- Fix shape to propose: do not spend attempts on `no_capacity`/`already_running` (or use a longer, capped backoff), plus a periodic sweep that re-queues exhausted failed dispatches for tasks still in an automated intake lane. Raising the 8-slot ceiling is the alternative; unconfirmed which is wanted.
- Sibling tickets: 6020 (schedule-lane slice of the same remark, in refinement backlog) and 5958 (outcome reporting). Treat 6013 as the umbrella; closing 6020 as duplicate is a human call.
- Related: jengowork-schedule-backlog-is-automated-but-every-run-ends-superseded-root-cause-5958-6020.md
