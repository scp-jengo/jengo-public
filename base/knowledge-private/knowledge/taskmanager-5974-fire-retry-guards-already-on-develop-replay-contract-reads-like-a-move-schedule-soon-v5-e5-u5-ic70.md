---
title: Task 5974 (automatic fire retry replays a stale fire) - the source-lane guard already exists on develop; a replayed contract reads like a move; scheduled soon
source: JengoWork task 5974 (board 3), Schedule-phase handler run 43, 2026-10-20
type: discovery
date_integrated: 2026-10-20
tags: [taskmanager, trigger-log, fire-retry, 5524, 4486, state-handler, schedule-phase, triage]
relevance_to_jengo: whoever refines or implements 5974 should start from what RetryAsync and the sweep already refuse, and from the open question how a retry reached a task in 'execute input'
---

# 5974: what the retry path already guards, what is missing, and why the incident is still unexplained

## Decision
Schedule backlog -> `soon` (V5/E5/U5/IC70). Not `now` (mid effort, mid urgency, open reproduction question), not `someday` (it is an automation defect that wastes agent runs and forces a manual put-back). Board 3 load that day: soon 11, someday 18, schedule ready 0, schedule backlog 20. Posted as a `[Handler outcome - soon: completed]` comment; task not moved, no score written (see [[jengowork-handler-run-correlation-id-never-reaches-session-statehandler-envelope-mismatch-5958]]).

## What origin/develop already refuses (read-only, TaskManager.Api)
`TransitionEventService.RetryAsync` (manual button + sweep share it) returns an error when:
- the log row is not `failure` / `skipped` / `refused_capacity`;
- `item.SwimlaneId != log.ToSwimlaneId` (the task has left the lane the fire was queued for);
- a newer log row exists for the same task and lane (`l.Id > log.Id`);
- the from or to lane no longer exists.
`TransitionFireRetryBackgroundService.RunOnceAsync` additionally selects only: transient failures (`HttpStatusCode` null or >= 500), `Attempt < delays.Length + 1`, `ResolvedByLogId == null`, `HandlerRunId == null` (handler runs belong to StateHandlerRetryBackgroundService), a 7-day lookback, the task still in that lane and the lane still `Automated`.

## What is still missing against the 5974 done-when
No check on `human_acceptance`, none on workflow state or an input-lane park, and no `superseded` outcome in the trigger log (the word exists only for StateHandlerRun rows, `StateHandlerStatuses.Superseded`). That is the small, certain part of the fix.

## The unexplained part (do this first in refinement)
The ticket says the retry moved 5621 from 'execute input' to 'execute backlog' while the task was parked in 'execute input'. With the source-lane guard above that should be impossible: the task is not in `log.ToSwimlaneId`. Two readings to separate by reading 5621's trigger-log rows and transition history (not the code):
1. The task really was in 'execute backlog' at retry time (re-entered by a person), the guard passed, and the "move" was never a move.
2. `RetryAsync` builds the contract from the ORIGINAL log row (`FromLaneName` = the row's from lane, `ToLaneName` = its to lane, `MovedByUserName` = "Automatic fire retry (task 5524)"). The prompt for the agent therefore says "Transition: execute input -> execute backlog, moved by Automatic fire retry" even though no move happened. Unverified hypothesis, but it fits the wording of the ticket.
If reading 2 is right, the fix is partly a contract change (say "replay of fire #N, task is now in <lane>") as well as the guards.

## Handler-run facts (same as the earlier Schedule-phase notes)
`GET /api/items/5974/handler-runs`: run 43, `schedule backlog`, entered by "Ready lane auto-advance", `dispatched`, attempt 3/3, no correlation id. `POST /api/items/5974/handler-outcome` with `JENGO_RUN_ID` = 404, nothing recorded. Sibling in the same class: task 5994 (UI action buttons without an expected-lane guard) is also in schedule backlog.
