# Board 3 backlogs do not drain: exhausted no_capacity runs fall outside the busy window, and dispatched runs never complete (task 6258)

Date: 2026-10-22. Project: taskmanager (JengoWork board 3). Dispatch: prioritize-lane score pass under the TODO template.

## What was observed

the owner reported 50 cards in refinement backlog and 16 in schedule backlog that nobody picks up. Live data
(`GET /api/boards/3/handler-runs?status=<s>` for each status, merged; the unfiltered call returns only the newest 50 runs):

| Lane | Cards | Last run failed/dispatch (exhausted) | Last run dispatched, no outcome | Last run failed/busy |
|---|---|---|---|---|
| refinement backlog | 50 | 32 | 16 | 2 |
| schedule backlog | 16 | 0 | 13 | 3 |

Every card has a run, so the "handler never fires" and "created directly in an automated lane" gaps are not the cause.

## Root causes

1. **Exhausted capacity refusals outside the busy window.** 33 refinement runs were queued in one burst on 2026-10-20 ~09:50Z.
   The executor answered 503 "No capacity" (8/8 slots) and each run spent its 3 attempts as `failed` / `dispatch`,
   BEFORE task 6013 (merged, v778) introduced the `busy` failure kind. `StateHandlerRetryBackgroundService` retries `busy`
   runs only while `QueuedUtc >= now - BusyRetryWindowHours (24)`, and `ReclassifyLegacyBusyRunsAsync` runs once per process
   start and only looks inside the same window. Runs 57 h old are neither reclassified nor retried: permanently stuck.
2. **`dispatched` runs never complete.** The handler session posts its decision as a comment but cannot file the outcome with the
   correlation id it is given (the prompt `dispatch-`/`auto-` id answers 404; only the `sh-<hex>` id from the activity log's
   `dispatched` event works, see the 5958 and 6251 notes). No transition is requested, the run stays `dispatched`, the card stays
   in the lane (sampled 6027 and 6193: comment present, no move). Nothing times out or re-fires a `dispatched` run.
3. Minor: ordering of retries is by queue time, not by priority score (the owner starts highest score first by hand).

## How to check next time

- Count cards per lane from `GET /api/v2/list/3/task` (paged), join with handler runs per status, group by last run `status|failureKind`.
- `refusalCode` and `capacityDiagnostics` are inside `statusDetail` (`no_capacity`, `already_running`, `file_conflict`).
- Do not re-fire dozens of stuck runs at once: that recreates the burst. Batch them to the free slots.

## Fix direction (left to the executor of 6258)

Age-independent, capped retry of exhausted `no_capacity` runs; a sweep that marks old `dispatched` runs stale and re-dispatches
them (highest priority score first, throttled to free slots); tests next to `StateHandlerExecutorApiTests`.

Related: [[jengowork-handler-run-correlation-id-never-reaches-session-statehandler-envelope-mismatch-5958]],
[[jengowork-handler-outcome-use-sh-agent-id-from-activity-dispatched-event-when-prompt-dispatch-id-404s-6251]].
