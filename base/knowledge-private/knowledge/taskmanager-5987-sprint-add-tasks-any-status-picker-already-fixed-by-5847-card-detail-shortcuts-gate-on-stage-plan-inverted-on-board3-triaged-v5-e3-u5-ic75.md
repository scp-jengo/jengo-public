---
title: TaskManager 5987 - "sprint Add tasks allows any status" triaged V5/E3/U5/IC75; the Sprints-screen picker was already fixed and is live (5847, PR #536/#537), what is left is the card/detail "Add to sprint" shortcuts gating on lane.stage === 'Plan', which is inverted on board 3
source: JengoWork task 5987 (board 3, TaskManager), TODO-labelled dispatch at `prioritize backlog`, session agent-6dfe43, 2026-10-20 (live meeting A8NAKO)
type: discovery
date_integrated: 2026-10-20
tags: [taskmanager, jengowork, prioritization-lane, score-first-triage, sprint-assign, planning-backlog, lane-stage-vs-phase-type, board-3, stale-bug-report, dispatch-label]
relevance_to_jengo: whoever refines 5987 (start with a live browser repro of the Sprints-screen picker, then align the two shortcuts); any session that gates UI on `lane.stage` on a typed board; any score-first pass where the described bug may already be shipped
---

# 5987 - "Add tasks" on a sprint offers tasks in any workflow status (V5 / E3 / U5 / IC75)

## What happened
- Task created from live meeting A8NAKO (2026-10-20) at `prioritize backlog`; the dispatch said "implement" but the transition context held the lane text, so this was a score-first pass (no worktree, no PR, no code). Same dispatch-label trap as 5534 / 5811 / 5903 / 5944.
- The reported behaviour (picker lists tasks of any status) is **already fixed and live**. Task 5847 (policy the owner 18-10) shipped as PR #536 (picker + `planningBacklogLaneIds`) and PR #537 (assign endpoints); both are in release build 736 (main 7640d6fb) and `GET /api/version` on tasks.a client project.com read `748 / 73fd6199` = origin/develop HEAD at triage time.
- Server rule: `SprintsController.SprintAssignRefusal` (lines ~224, used at ~447 AssignItem and ~1063 AddTask) answers 400 for any lane that is not `SprintLifecycleService.IsPlanningBacklogLane`. A wrong assignment cannot land through those two endpoints.
- Board 3 is typed: phase 15 "Plan" (phaseType `plan`) with lane 1766 `plan backlog` (laneType `backlog`). `planningBacklogLaneIds` therefore returns exactly lane 1766, and the Sprints-screen picker offers only that lane's tasks. Static reading says the Sprints-screen picker cannot show other statuses on board 3 today.

## The residual gap (why the ticket is still worth doing)
- `BoardView.tsx` Card button (`laneStage === 'Plan'`, ~line 2060) and `TaskDetailPanel.tsx` `canAddToSprint` (`currentLane?.stage === 'Plan'`, ~line 799) still use the legacy stage string, not the planning-backlog rule.
- On board 3 the API reports `stage: 'Prioritize'` for the real `plan backlog` lane (1766) and `stage: 'Plan'` for most `... ready` lanes (prioritize ready, schedule ready, refinement ready, quotation ready, plan ready, execute ready, review ready, testing ready, deployed) plus `plan blocked`. So the shortcut is shown on the wrong lanes (the server then 400s) and missing on the right one. Gate is inverted relative to the policy.
- The `plan` action in SprintsController (~line 688, task 4489) is a different, deliberate path (Refined -> Planned into a sprint); do not fold it into this fix.

## Scoring decision
- V5 / E3 / U5 / intent_confidence 75. Intent below 80 because I could not tell which screen the owner used in the meeting; if it was the Sprints-screen picker, live data says it cannot happen, so refinement must start with a live browser repro there before touching code.
- The PUT of `{"value":5,"effort":3,"urgency":5,"intent_confidence":75}` echoed 200, status unchanged, `advance_hold_stage` null. The later `PUT status="prioritize ready"` echoed `schedule backlog` and a re-GET after 7 s confirmed it: **no confidence hold fired at 75 (< 80)**. Same as 5985 (IC72) one hour earlier, and different from 5811 (IC70, 2026-10-18, parked + 403). So the "< 80 parks the task" note from 5811 is not reliable on 2026-10-20: after the score PUT read `advance_hold_stage`, and after the status PUT read the echoed status; do not promise a park or a lane in the comment before the echo.

## Reusable
1. A bug report from a meeting can describe a state that a ticket from two days earlier already fixed. Before scoring, `git grep` the named UI string on origin/develop, read the test names (`SprintsView.test.tsx` carried the 5847 policy comment) and `GET /api/version` to see whether the fix is live. Then look for the sibling surfaces that still use the old rule.
2. On a typed board never trust `lane.stage`: it comes from a legacy resolver (`ready`-kind lanes resolve to `Plan`, a backlog-typed lane of the Plan phase resolves to `Prioritize`). Gate on `phaseType` + `laneType` (`planningBacklogLaneIds` on the client, `IsPlanningBacklogLane` on the server).
3. Read-only checks that worked: `GET /api/boards/3/swimlanes` and `/phases` with the shared API key (lane stage, laneType, phaseId), `GET /api/version`, `C:\buildagents\taskmanager\build-status.json` (tests red on main with 39 failures; deployedBranchVersion 736 vs developVersion 748).

## Links
- taskmanager-board3-prioritize-lane-status-names-renamed-prioritized-is-now-prioritize-ready-5944.md
- taskmanager-5811-wf8-score-first-triage-honest-intent-70-parks-at-80-hold-status-put-403-correct-the-announced-move.md
- taskmanager-5903-subtasks-loading-blocks-triaged-v5-e3-u5-ic85-panel-has-no-loop-score-write-auto-advances-past-prioritized.md
- taskmanager-5985-project-folder-structure-audit-triaged-v5-e3-u5-ic72-jengo-knowledge-is-a-board-8-unfiled-boards.md
