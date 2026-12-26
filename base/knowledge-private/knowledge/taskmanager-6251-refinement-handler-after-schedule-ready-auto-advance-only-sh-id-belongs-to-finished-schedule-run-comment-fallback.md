# Refinement handler on a task that just auto-advanced out of schedule: the only `sh-` id belongs to the finished schedule run (task 6251, 2026-10-22)

Task 6251 (board 3) went `schedule backlog -> schedule ready` and the lane auto-advanced it to `refinement backlog` within a second (handler outcome 18:45:36). A refinement dispatch followed at 19:01 under the generic TODO template.

## What the activity log looked like
- Newest `dispatched` event: `sh-2af3217b...` via the **schedule backlog** lane (18:44:11). That run already has `handler_outcome ... completed` and a `moved` event.
- The refinement dispatch itself wrote only an `assigned` (Jengo) event. No second `dispatched` event, so no `sh-` id for the refinement run.
- `report_handler_outcome` with the orchestration `run-93c7a9a6f365` id: `Rejected (404): no handler run on this task has that correlation id`.

## Decision
Do NOT reuse the schedule run's `sh-` id for the refinement outcome. It is a different, already completed run: the outcome would be attributed to the wrong lane and a `request_transition_to` could move the task on a stale contract. Fallback used: description-only `update_task`, one `comment_on_task` with a TL;DR, task left in `refinement backlog`.

## Content finding (refinement)
The card already met the board's Definition of Ready, so refinement added only an "Implementation notes" section (exact condition to swap at StartAsync line 246, `lanes` loaded with `.Include(Phase)` at line 188, line 427 can simply write null because the keep-in-place branch at 358 already takes every forward-execution lane, test shape, PR #574 delta). PR #574 turned out to be a +7/+81 line warning-log change, not a stale re-merge; the earlier prioritize note guessed otherwise.

## Reuse
In a handler session: read `get_task_activity` first and check that the newest `dispatched` event belongs to THIS lane (compare the lane name in the detail text with the lane the task is in now). If it names an earlier lane, treat it as "no sh- id" and go straight to the comment fallback. Related: jengowork-handler-sh-correlation-id-is-in-activity-dispatched-event-report-handler-outcome-works-5968.md, jengomail-6223 (same no-dispatched-event case).
