---
title: Schedule and prioritize lane handlers on board 3 - how each lane is wired, why timeouts are delivered dispatches, why schedule runs never complete
source: JengoWork task 6217 refinement pass (live trigger log, handler runs, jengo-agi and taskmanager develop code), 2026-10-22
type: discovery
date_integrated: 2026-10-22
tags: [taskmanager, jengo-agi, state-handler, phase-handler, schedule, prioritize, trigger-log, httpclient-timeout, board-3]
relevance_to_jengo: any future work on the intake lanes (prioritize, schedule, refinement) starts from how each lane is really wired; the 30 s timeout rows are not failed dispatches
---

# Board 3 intake lanes: wiring and failure modes (task 6217, 2026-10-22)

## Two different wirings under the same "automated" label
- **prioritize backlog**: `Automated=true`, NO handler trigger. `FireTriggersAsync` falls through to the Automated-flag webhook (trigger id 0). No `StateHandlerRun`, no `stateHandler` envelope, so no `sh-` correlation id for the session. Only protection: `TransitionFireRetryBackgroundService` (task 5524), delays 1,5,15,60 min = 5 fires in total. The lane instructions still say "moves the task to prioritized" (a lane that no longer exists; it is "prioritize ready").
- **schedule backlog**: has a handler trigger, so `FireTriggersAsync` calls `QueueHandlerAsync` directly. `PhaseHandlerRegistry` / `IPhaseHandler.OnBacklogEnterAsync` is only reached on the FIRST entry (before the marked trigger exists). Any new behaviour keyed on phase_type must hook BOTH the trigger branch and the dispatcher, or it only works once.
- jengo-agi side: `TransitionExecutorService.DispatchAsync` always ends in `SpawnAgentAsync`. `PrioritizeHandler.IsRuleBased` is only printed into the prompt ("Rule-based (no LLM required)"); nothing branches on it. The jengo-agi poller never mentions the schedule or prioritize lanes: the flow is purely event driven, there is no backstop sweep.

## HttpClient.Timeout rows are mostly DELIVERED dispatches
Trigger log of board 3 (`GET /api/boards/3/trigger-log?limit=500`, newest 500 rows, about 1 day on a busy board): 9 rows "The request was canceled due to the configured HttpClient.Timeout of 30 seconds" (null HTTP status). The next fire of the same card is nearly always 503 "An agent is already running this task" (card 6216: timeout 20:36:25, refusal 20:38:03). So the agent had started, the answer was late or lost; the refusal is logged as `refused_capacity` and the retry chain spends its remaining fires on it. `SpawnAgentAsync` awaits the SignalR broadcast and `OnWorkPickedUp` (a JengoWork round trip) before returning; that is the hypothesis, not yet measured (follow-up task 6267 measures first).
The API window is 500 rows, so a "failed 5 times" chain from an earlier day cannot be reproduced afterwards: read the log the same day.

## Why schedule runs never complete
11 schedule-backlog runs `dispatched` with no outcome (0.3 to 35 h old), 10 `superseded` by a person. The session prompt carries `run-...` / `dispatch-...` / `auto-...` ids; `report_handler_outcome` answers 404 for them, so the decision stays a comment and the run never completes. Nothing times out a `dispatched` run (task 6258 owns that sweep). Full sessions: prioritize 358 s / 209 KB, schedule 309 s / 190 KB for card 6222.

## Scores used to pick rule thresholds
Priority score = V x U / E^2 (`PriorityScore.Compute`). Live board: soon median 0.62 (p25 0.60), someday 0.39 to 1.67, refinement backlog (the "now" outcome) median 1.6 and 58 cards deep, schedule backlog 11 cards between 0.05 and 1.6. Rule chosen in 6217: >= 1.0 now, 0.3 to 1.0 soon, below 0.3 someday.

## Tooling gotchas met on the way
- The v2 task list JSON (`/api/v2/list/3/task?page=N&include_closed=true`, pages 0 to 6) contains bytes that break Python's default cp1252 open on Windows: always `open(path, encoding="utf-8")`.
- `GET /api/boards/{id}/handler-runs` unfiltered returns only the newest 50 runs; query `?status=dispatched|failed|completed|superseded` and merge.
- A second `curl -o` to the same C:/temp file silently replaced the first dump; stamp output names per call.
- The task was moved to plan backlog by the connector account two minutes before my description edit and superseded the refinement handler run; `get_task_activity` showed the move, my own calls had made none. Check activity before assuming a PUT caused a move.

Related tasks: 6217 (schedule rule), 6267 (executor fast ack), 6268 (prioritize light path), 6258 (stale dispatched sweep), 6020 (duplicate of the schedule ask), 5524 (fire retry), 5525 (no-instruction skip).
