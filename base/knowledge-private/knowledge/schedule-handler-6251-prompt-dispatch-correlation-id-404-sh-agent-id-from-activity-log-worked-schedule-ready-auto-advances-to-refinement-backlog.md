# Schedule-phase handler (task 6251): the prompt's `dispatch-...` correlation id 404s, the `sh-...` agent id from the activity log works

Date: 2026-10-22. Board 3 (Jengo Work), task 6251, handler run 423, lane `schedule backlog`.

## What happened
- the owner moved the task `prioritize ready -> schedule backlog`; the lane's own automation (task 5848) started Jengo. The prompt arrived under the TODO template, with a contract line `CorrelationId (for report_handler_outcome): dispatch-6251-<hex>`.
- `report_handler_outcome` with that `dispatch-...` id: `Rejected (404): no handler run on this task has that correlation id`. `GET /api/items/6251/handler-runs` showed run 423 `status: dispatched, attempt 1/3`, and does not expose any correlation id field.
- The task's activity log has a `dispatched` event whose detail reads `started Jengo on demand: agent sh-2af3217b29ac4492b8da3276e86b42e7 via the 'schedule backlog' lane's own automation`. Passing that `sh-...` id as `correlation_id` worked first try: `run_status: completed, transition_result: moved, pending_approval: false`.
- The outcome summary was posted on the task as one comment (`[Handler outcome - schedule backlog: completed] ...`) and the task moved `schedule backlog -> schedule ready`, which auto-advanced to `refinement backlog` (default transition of schedule ready).

## Why it matters
Earlier schedule/prioritize passes (5958, 5999, 5998, 6195, 6196, 6251's own prioritize pass) concluded "no correlation id, post the outcome as a comment, never move the task". When the activity log carries the `sh-<hex>` agent id of the CURRENT dispatch, that id is the real handler-run correlation id and the proper outcome call works, including the one requested transition. The `dispatch-...` / `auto-...` ids in the prompt header are not always the live one (a retry issues a new one).

## How to apply
1. Read `get_task_activity` first: look for the newest `dispatched` event and take the `sh-<32 hex>` id from its detail.
2. Call `report_handler_outcome` with that id, `outcome: completed`, ONE `request_transition_to` lane from this phase (someday / soon / schedule ready), a short English summary (it is posted as the comment) and an `evidence` object.
3. If the prompt's `dispatch-...` id 404s, try the `sh-...` id once; do not loop. If that also 404s, fall back to the comment-only path from the 5958 precedent.
4. Verify with `get_task` (status) and `get_comments` (one outcome comment, no duplicate). A 404 posts nothing, so retrying does not double-comment.

## Scheduling rule of thumb used
Do it now (schedule ready) when: bug still reproduces on the current develop tip, fix is small (effort <= 3), value and urgency are mid or higher, no blocker and the task text already holds Done when / How to test. Someday/soon are for work that is real but not worth a slot yet.
