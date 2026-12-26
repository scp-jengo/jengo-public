# TaskManager 5901 - sprint end leaves a parked task in "prioritization input" (triage, 2026-10-19)

Dispatched as TODO while the live status was `prioritization backlog` (zero comments): treated as a
score-first triage, no worktree, no PR (same dispatch-label trap as task 5395). Scored V5 / E3 / U5 /
IC 74. IC 74 < threshold 80, so the confidence gate parked the task in `prioritization backlog` with an
advance hold ("parked for human approval"); an agent forward move to `prioritized` is refused until a
human approves, so the triage correctly ends there.

## The ticket's premise is half wrong

The ticket (meeting IERLFV, 2026-10-19) says the sprint-close handler / a "cycling resolver" sends
unfinished tasks to `prioritization input`. Read on origin/develop:

- `SprintLifecycleService.EndAsync` (called by `POST /api/boards/{b}/sprints/{s}/end`, alias `/finish`)
  already returns unfinished tasks to the planned lane (`FindPlannedLane`: lane named "planned", else the
  first ready-kind lane). Board 3 has lane 35 "planned". The legacy `/close` does the same and is human-only.
- There is no "cycling resolver" anywhere in TaskManager.Api.

## Real trail (task 5726, the task from the meeting; GET /api/boards/3/transition-log?taskId=5726 and /api/items/5726/activity)

- 23:32:51 comment "sprint 21 ended - returned to planning" (written by the ending actor BEFORE the gates run)
- 23:33:58 `todo -> prioritization input`, actor the owner (human), reason "[Needs input]" - a manual park
- 23:34:02 activity "sprint 21 ended - kept in prioritization input" - a second End pass

So the task was parked by hand one minute after the first End pass, and the second End pass kept it.

## Confirmed defect

`SprintLifecycleService.IsExecutionLane(lane, todo)` = `!IsPlanningLane && !IsAcceptanceOrBeyond && lane != todo`.
It is a NEGATIVE test, so every other lane counts as "execution": `prioritization input`, `needs input`,
`prioritization backlog`, schedule lanes... A task there is only detached (`SprintId = null`, carryover row
with `CarryoverLane = from.Name`) and never returned to planned. From `prioritization input` the lane's
allowed exits are `prioritization backlog` / `prioritized`, so the task detail page has no planning action -
exactly the ticket's "planning button missing".

## Unknown / candidates (not verified - refinement must probe)

- Why the FIRST End pass did not move the task `todo -> planned`. Not stored (failures are only in the End
  response). Candidate: live board 3 `todo` lane AllowedTransitions = [needs input, blocked, busy, 1468], no
  `planned`; `VerifyGateService.CheckAllowedTransitions` only restricts AGENT actors (humans skip it) and has
  one bypass (accept obsolete). If End was called by an agent/API key the return fails with `allowed_transition`.
- `EndAsync` writes the "returned to planning" comment before the gates, so it appears even when the move is
  refused (task stays in todo, sprint stays active, `finished=false`).

## Fix sketch for whoever refines/builds it

1. Make `IsExecutionLane` positive (Execute-stage lanes only: `WorkflowStageResolver.StageOf == Execute`),
   and route intake / human-input lanes through the normal return-to-planned path (`sprintEndReturn` already
   opens any governed edge INTO Plan; parking lanes are not back-steps so `BackwardTransitionMap` is silent).
2. Decide + test the agent-caller case (allowed transitions) - e.g. a sprint-end-return bypass beside the
   accept-obsolete one.
3. Move the reason comment after the gates (or reword it when the move fails).
4. Tests live in `TaskManager.Api.Tests/SprintLifecycleApiTests.cs`.

Open product call (default = ticket's expectation: return to planned): a task deliberately parked in a
human-input lane at sprint end - return to planned (loses the "waiting on a person" state) or stay parked.

## Scoring notes

- Scale snapped the PUT: value 6 -> 5 and urgency 6 -> 5 (effort 3 and IC 74 stayed), apparently to a coarse
  set; send 1/2/3/5/8 style values to avoid surprises.
- A below-threshold IC written by an agent creates a `[CONFIDENCE] ... parked for human approval` comment and
  `advance_hold_stage = prioritize` on the same PUT; do not retry the forward move.

Related: taskmanager-5395-remove-task-chat-panel-triaged-v3-e5-u2-controller-also-hosts-dispatch-5023-already-mitigates-small-screens.md
