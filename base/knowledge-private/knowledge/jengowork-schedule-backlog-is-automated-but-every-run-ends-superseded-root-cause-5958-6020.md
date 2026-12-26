# JengoWork board 3: the schedule backlog IS automated, but no handler decision ever lands (task 6020)

Date: 2026-10-20. Ticket 6020 ("Schedule backlog: add automation to advance tasks"), from the A8NAKO meeting
("the scheduling backlog does not auto-advance tasks"). Triaged V8 / E5 / U8 / IC65, prioritize lane, no code.

## What the live data says (read, not guessed)

- `GET /api/boards/3/swimlanes`: lane 1635 `schedule backlog` has `automated: true`, `executionMode: automatic`,
  with handler instructions (route to someday / soon, or to `schedule ready` for "now"). Lane 1766 `plan backlog`
  has `automated: false` and no instructions. In the meeting the owner said "the planning backlog does not have
  automation" and, a minute later, "the scheduling backlog is apparently not working" - two different lanes, one
  conversation. The ticket text says scheduling.
- `GET /api/boards/3/handler-runs` (50 rows returned): 35 runs on `schedule backlog`, 15 on `refinement backlog`,
  ALL `superseded`. The detail on every schedule run reads "task moved to '<soon|schedule ready|someday|prioritize
  ready>' by the owner without a handler outcome". 26 of the 35 had burned all 3 attempts (a session was
  dispatched three times and none could report).
- So the automation fires, a session even reaches a decision (task 6000's session decided SOON and wrote it as a
  comment), but the decision is never filed, so the task sits in the lane until a person moves it. the owner moved
  26 by hand in one day.

## Root cause

Same as JengoWork task 5958: the handler session never receives the run's `sh-...` correlation id (TaskManager
nests it in `stateHandler.correlationId`, jengo-agi reads the top-level field), so `POST /api/items/{id}/handler-outcome`
404s. 5958 is at `quotation approval` (a quote waiting for a human) - approving it is the real unblocker.
6020 is therefore mostly a duplicate of / dependent on 5958; the residual is (a) a fallback so an unreported run
cannot strand a task (e.g. a sweep that acts on runs with attempts exhausted and no outcome) and (b) whether the
plan backlog should be automated at all.

## Reusable method

1. When a ticket says "lane X has no automation", check `automated` and `executionMode` on the lane in
   `/api/boards/{id}/swimlanes` BEFORE assuming it is unconfigured.
2. Then read `/api/boards/{id}/handler-runs`: group by (swimlaneName, status, statusDetail). "superseded ...
   without a handler outcome" on every row = the handler ran but never reported; a dispatch/failed row = executor
   problem instead. These are different bugs with the same symptom ("tasks do not advance").
3. A `created-<id>-<hash>` or `auto-<id>-<hash>` CorrelationId in a prioritize-lane prompt is an audit id, not a
   run: `GET /api/items/{id}/handler-runs` is `[]` for it. Score via PUT and move; do not call handler-outcome.
4. Moving a task out of prioritize with IC65 did NOT trigger a hold (IC75 and IC78 passed on 5989/6000; IC74 held
   on 5901 - so the advance gate is not a plain threshold on this field; do not infer a hold from the number). The move landed in `schedule backlog`, and the
   schedule handler immediately dispatched for the task itself (run 72, 503 "agent already running" because this
   very session was still alive - the retry sweep covers it).

Related: jengowork-handler-run-correlation-id-never-reaches-session-statehandler-envelope-mismatch-5958.md,
taskmanager-6000 notes (score badge) for the schedule-phase outcome-as-comment workaround.

## Update 2026-10-20 (schedule pass on 6020 itself)
Run 72 (schedule backlog, entered by Ready lane auto-advance) dispatched inside the TODO template; decided SOON (V8/E5/U8/IC65; same scores as other soon-lane tasks, fix 5958 already NOW, residual fallback + plan-backlog automation cannot be scoped until 5958 ships). Outcome posted as comment 30239, task left in schedule backlog; POST /api/items/6020/handler-outcome with JENGO_RUN_ID = 404, run stays dispatched 3/3. Transcript A8NAKO (08:10 plan backlog has no automation; 08:14 schedule backlog not working, 26 tasks moved by hand) confirms the ticket intent. Promote to schedule ready once 5958 is merged and deployed.
