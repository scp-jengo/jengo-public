---
title: TaskManager handler runs - busy refusals need their own counter, and a classifier fix must reclassify rows already stored (task 6013)
source: JengoWork task 6013 (board 3), taskmanager PR #556, session run-973656c4f87b
type: discovery
date_integrated: 2026-10-21
tags: [taskmanager, jengowork, state-handlers, retry, background-service, board-3, automation]
relevance_to_jengo: The automated backlog lanes on board 3 (refinement, schedule) are what move the owner's task list without a person. When they stall, the whole pipeline stalls; this explains why they stalled and how the retry design now works.
---

# Handler runs: busy refusals vs. broken dispatches

## What happened
On board 3 the automated backlog lanes looked "switched off" (38 tasks in refinement backlog, 15 in schedule backlog). They were not off. Handler runs were dispatched, but jengo-agi refused many of them: HTTP 503 `No capacity available (max concurrent agents reached)` (8/8 slots) or `An agent is already running this task`. `StateHandlerRetryBackgroundService` treated that as a broken dispatch: backoff 60 s x attempt, max 3 attempts, so the budget was gone in about 3 minutes and nothing ever re-queued the run.

## Design that shipped (PR #556)
- New failure kind `busy` (`TransitionEventService.IsBusyRefusal`: HTTP 429, or text containing `no capacity` / `max concurrent agents` / `already running`). "Executor unreachable" stays `dispatch`.
- Busy runs are retried every `StateHandlers:BusyRetrySeconds` (300) until `StateHandlers:BusyRetryWindowHours` (24) after `QueuedUtc`, oldest first, then stay failed and visible.
- **Separate counter.** `StateHandlerRun.Attempt` is three things at once: the budget of real dispatch failures, the optimistic-concurrency claim token of `RetryHandlerRunAsync` (`WHERE Attempt == run.Attempt`), and the trigger for rotating the correlation id. Letting busy retries bump it made `attempt` run past `maxAttempts` and starved a later real failure of its retries. Fix: a new `BusyRetries` column (additive `ALTER TABLE ... DEFAULT 0` via `TryExec`), and the busy claim uses `Attempt == x AND BusyRetries == y`.
- **A classifier fix does not rescue rows already stored under the old class.** The ~36 refinement runs and the schedule runs that had burned their 3 attempts that day were stored `failed` + `dispatch`, detail `executor answered HTTP 503: No capacity ...`. The new kind alone would have left exactly the list the owner was looking at stuck after the deploy. The retry service now reclassifies them once per process start (SQL narrows on status/kind/attempt/window/detail prefix; the busy text is decided in memory with the same classifier), moving their old attempts into `BusyRetries`.

## Traps
- **Two retry mechanisms exist.** `StateHandlerRetryBackgroundService` owns runs of handler triggers (task 4681). `TransitionFireRetryBackgroundService` (task 5524, 1/5/15/60 min, 5 fires, loud exhaustion) owns fires of Automated-flag lanes WITHOUT a handler trigger (TriggerId 0, no run row, `refused_capacity` outcome). Check which one a lane uses (`GET /api/boards/3/handler-runs` has rows or not) before diagnosing a stall.
- **Tests:** the sweeper is a singleton shared by the whole `IClassFixture` class, so a once-per-process flag is already spent by an earlier test. A test of the one-time reclassification builds a fresh `new StateHandlerRetryBackgroundService(scopeFactory, config, NullLogger)`. The test DB is shared too: other tests' runs get swept by the same call, so assert only on your own items.
- Runs that dispatch but never report an outcome are a separate cause (task 5958, correlation id missing from the dispatch prompt); fixing the retry does not make tasks move by themselves.
- Board 3 finish move for an execute dispatch is `execute ready`, which auto-advances to `review backlog` (see the board-3 finish-move note in memory).

## Reuse
Any retry sweep that classifies failures: (1) ask whether the failure is "not accepted yet" (wait, bounded window) or "broken" (budget); (2) do not let the wait share a counter that also acts as a claim token or budget; (3) when you add a class, add the one-time reclassifier for rows already stored under the old class, and test the rows that must stay closed (unreachable executor, outside the window).
