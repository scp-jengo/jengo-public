---
title: TaskManager 6269 - sprint assign never moves the lane; "plan ready" is the sprint-assigned hold (prioritize pass)
source: JengoWork task 6269 (board 3), prioritize backlog handler pass 2026-10-22, live meeting V14X8E
type: discovery
date_integrated: 2026-10-22
tags: [taskmanager, sprint, plan-ready, workflow-v2, prioritize, stale-base-checkout]
relevance_to_jengo: a future implementer of the assign/unassign fix, and anyone reading TaskManager code from the shared base checkout
---

# Sprint assignment does not move a task to plan ready

## Core claims
1. The design already says what the owner expects. `SprintLifecycleService.IsPlanningBacklogLane` documents that on a typed plan phase "the typed plan ready lane holds already-assigned tasks"; the test `TypedModel_PlanBacklogAssignable_PlanReadyNot_AndLockKeysOnPhaseType` pins that plan backlog is assignable and plan ready (sprint-assigned hold) is not.
2. The code never performs that move. `SprintsController.AssignItem` (`POST /api/boards/{b}/sprints/items/{id}/assign`) only sets `WorkItem.SprintId` and records the ledger row. `UnassignItem` clears `SprintId` only. The batch `Plan` endpoint moves Refined tasks into `FindPlannedLane` (plan backlog) and stops there unless `ReleaseNow` pushes them to To Do. So plan backlog -> plan ready is a missing step, not a design question.
3. Board 3 lane ids: plan backlog 1766 (default transitions include plan ready 35), plan ready 35 (ready, default transition execute backlog 37), prioritize ready 1629.

## Building blocks for the fix
- `Plan` already has a gate-checked `TryMoveAsync` (`SprintLifecycleService.BlockingFailuresAsync` + `ActivityLogger.Log` + `RecordTransitionAsync` after commit) - reuse it for assign.
- `SprintPlanLock.CheckMoveAsync` allows forward/sideways moves inside the planning half (plan backlog -> plan ready), so the plan-lock does not fight the new move.
- `SprintAutoAttach.AppliesTo` treats any plan-phase lane as a Planning-exit source, so sprint Start from plan ready already works.
- Open design edges for the refinement: assigning into the already running sprint (stay in plan ready vs `ReleaseNow` style release; proposal: stay), and unassign after the sprint started (only plan ready can return to plan backlog).

## Process finding (the reusable bit)
`C:\projects\taskmanager` (the shared base checkout) was sitting on `main`, far behind `origin/develop`. The Grep tool over it returned zero hits for "sprint" in `*.cs` - a silent false negative, not "no such code". Read TaskManager source with `git fetch origin develop` + `git grep ... origin/develop` / `git show origin/develop:<path>` instead of grepping the working tree.

## Dispatch notes
- The dispatch said "TODO / implement" but the live lane was `prioritize backlog` (transition `draft ready -> prioritize backlog`, CorrelationId `auto-6269-e86b8a94`). The lane description (score value/effort/urgency/intent confidence, rationale comment, move on) is the real instruction; no code was written.
- `report_handler_outcome` with the `auto-...` correlation id returned 404 "no handler run", same as the `run-` ids on other prioritize/schedule passes; the rationale went out as a comment instead. `get_task_activity` had no `dispatched` event to take an `sh-` id from.
- Scores set in one `update_task` (value 13, effort 8, urgency 8, intent_confidence 75) did not move the task by themselves; a `status: prioritize ready` PUT after the comment landed and the existing auto-advance then hopped it to `schedule backlog`.

## Connections
- [[taskmanager-6261-two-sprint-screens-feature-split-sprintsview-vs-boardsprintsview-prioritize-pass]] (adjacent sprint UI task, same day)
- jengowork-handler-outcome-use-sh-agent-id-from-activity-dispatched-event-when-prompt-dispatch-id-404s-6251
