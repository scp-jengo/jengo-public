---
title: Task 5438 (plan blocked lane, PR #367) - a LaneKind none parking lane is a back door around every gate keyed on the planned/ready origin
source: taskmanager task 5438, PR <github-org>/taskmanager#367, 2026-10-14 (REVIEW dispatch, CHANGES REQUESTED, review_confidence 20)
type: pattern
date_integrated: 2026-10-14
tags: [taskmanager, lanes, lane-kind, gates, sprint-required, execution-release, stage-resolver, typed-lanes, review, bundled-pr]
relevance_to_jengo: adding a lane to the TaskManager default board is never just a DefaultLanes row; gates and stage logic key on the ORIGIN lane's name/kind, so a new lane with kind none silently opens a side door past them
---

# What happened
PR #367 bundles four tasks (5415 ready lane, 5438 plan blocked lane, 5448 non-code DoD exemption, 4599 review-exit gate).
For 5438 it adds `plan blocked` (sort 12, `LaneKinds.None`) between `planned` and the execution `blocked` lane, plus
name-based additions to the parking-lane lists (BackwardTransitionMap, WaitingLaneNames, comment gate, epic rollup, worklog).
The sibling review for 5448 (same hour, same head 7e3176c) had already requested changes for the four red tests; this review
covered the lane only.

# The pattern
Two Planning-exit gates key on the ORIGIN lane, not on "the task is planning":

- `SprintAutoAttach.AppliesTo` (sprint_required, task 5262) needs `from.Name == "planned"`.
- `VerifyGateService.CheckExecutionRelease` (task 4362, agents only) needs `from.LaneKind == ready`.

A lane with kind `none` matches neither. Verified live with a throwaway WebApplicationFactory probe on the PR head, board without
a sprint: `planned -> todo` = 422 `sprint_required`, but `planned -> plan blocked -> todo` (one comment on each hop for the
comment gate) = 200 and the task sits in `todo` with `SprintId = null`. The execution-release skip for agents is the same shape
(read from code, not run). Removing `todo` from `DefaultTransitions` would only hide the one-click: `/move` and `/transition`
accept any lane, and `AllowedTransitions` only restricts agents on lanes an admin configured.

Second half of the same trap: `WorkflowStageResolver.StageOf("plan blocked", "none")` is null, so the lane shows no stage, and
the sprint-assign exclusion (`SprintsController.AssignItem` -> `SprintLifecycleService.IsPlanningLane`) holds only BECAUSE the stage
is null. Fix the kind and the exclusion silently flips. An exclusion that rests on a null needs an explicit rule (here: the new
`blocked` lane type from the #5397 enum, which the refinement comment on 5438 had already chosen over `human-input`).

# How to apply
When a PR adds a lane to `DefaultBoardFactory.DefaultLanes`:
1. grep every gate for `from.Name ==` / `from.LaneKind ==` / `ToLaneName` / `FromLaneName`; for each, decide whether the new lane
   is a legal detour around it. Probe with a real two-hop move, not by reading (the comment gate needs a fresh comment per hop).
2. Check `StageOf(name, kind)` for the new lane; null = no stage badge and "not a planning lane" for sprint code.
3. Prefer kind `ready` + an explicit lane TYPE for the exclusion over kind `none` + accidents.
4. Check the typed-lane enum (`LaneTypes`) when the refinement names a type; `BoardsController` validates against `LaneTypes.All`.
5. A passing `dotnet build` says nothing here; the four red tests in the same PR were also invisible to "Builds clean".

Related: [[taskmanager-5448-non-code-exemption-keyed-on-manual-pr-links-misses-code-tasks-pr367-review]] (same PR, other findings),
[[taskmanager-5262-planning-exit-gate-pr313-merged-lane-name-gate-hits-all-79-live-boards-zero-sprints]] (the sprint gate that is bypassed),
[[taskmanager-human-input-lane-5407-typed-lane-inert-until-each-consumer-reads-it-planning-lane-name-based-scratch-instance-launch-profile]]
(typed lanes are inert until each consumer reads the type).
Per `BoardTemplateMigrationService`, rolling a new default template out to existing boards is a separate reviewed step - so
board 3 will not get the lane from this PR either; the PR should say how it does.
