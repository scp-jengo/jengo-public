---
title: TaskManager 5806 (WF-2) phase_type dispatch - post-merge independent review approved; develop's full suite carries 39 pre-existing reds; an AUTO-ADVANCE comment claimed 'deployment' while the status stayed review
source: JengoWork task 5806 / <github-org>/taskmanager PR #522 (merge 0363a0e, version 711), REVIEW dispatch 2026-10-18
type: discovery
date_integrated: 2026-10-18
tags: [taskmanager, review, phase-type, dispatcher, board-3, full-suite-baseline, auto-advance, deploy-verified-gate]
relevance_to_jengo: reviewing a task whose PR a coordinator already merged; judging a full-suite red count against the base; board 3 review ends in feedback
---

# TaskManager 5806 (WF-2): handler dispatch on (phase_type, lane_type)

## Shape of this review
The coordinator (Agent-B) finished the crashed implementation, reviewed and merged PR #522 at 19:07:20Z; the task reached `review` ~45s later and a REVIEW dispatch followed. The merge is not undoable, so the job was an independent post-merge check of the merged code against the task text, not a gate. Verdict APPROVED, `review_confidence` 78 (coordinator had 85), no `test_confidence` (nothing was exercised on a running environment; live was v699, the merged build 711).

## What the dispatcher does (so the next reviewer need not re-read 945 lines)
- `TransitionEventService.PhaseDispatch.cs`: after `FireTriggersAsync` finds no matching trigger and before the Automated-flag fallback, `TryDispatchPhaseHandlerAsync` runs. It acts only when ALL hold: target lane `LaneType == backlog` AND `PhaseId` set, lane not `Automated`, not auto-tested, the phase's `PhaseType` has a registry handler, and NO any-source trigger exists on the lane (even a disabled one = admin off-switch). It then seeds default instructions (only if the lane has none), creates a `[phase-handler]`-marked any-source trigger whose `allowedLanes` are the phase's own input/approval/blocked/waiting/option/ready lanes, and calls the existing `QueueHandlerAsync`. Later entries match that trigger in the normal path.
- `ReadyLaneAutoAdvanceService.FindByPhaseNameAsync` now resolves through phase rows when a row matches the lane's PhaseName; `ConfidenceAdvanceService.TryAdvanceAsync` falls back to `PhaseForwardTargetAsync` only when no canonical lane NAME exists on the board.

## How board 3 was shown safe (reuse this probe)
`GET /api/boards/3/swimlanes` + `/api/boards/3/phases`: the only backlog-typed lane with a `PhaseId` is `schedule backlog` (phase 2, type `custom`); `prioritization backlog` has no `PhaseId` and is Automated. Board 3 has 2 phase rows (both `custom`; the WF-1 backfill skips a board that already has any row), so the dispatcher is a no-op there until a phase is retyped. Other boards get phase rows from the backfill after deploy, so the dispatcher goes live on them then.

## Full-suite red count needs a base comparison
Full run on merged develop (parallel, 12 min): 2958/2997, 39 red (SprintLifecycle, SprintManagement, SprintTimebox, WaitingLane, TerminalWorkflow, PlanBlockedLane, ExecutionLaneGuardrails, WorkflowActionZones, Epics, BoardMode, AutoTestDispatch). Re-running those 11 classes on the pre-merge base bf22bf6 gave 40 red; sorted `[FAIL]` lines compared with `comm` showed head is a strict subset (the 40th is a time-window flake). So the reds are develop-wide, not from #522; the PR's own "316/316" was a filtered run. Method: build both worktrees `--no-incremental`, run the failing classes on each, `sort -u` the `[FAIL]` lines, `comm -13 base head`.

## Status mechanics (same dead end as the 5819 note)
- The AUTO-ADVANCE comment "advanced to 'deployment'" was NOT actuated: a GET straight after still read `review`. A comment that announces a move is not the move - read `.status.status`.
- `PUT testing` -> 422 `comment`, then 422 `deploy_verified` (missing: deployment); `PUT deployment` -> "not in the allowed transitions" (review allows todo, busy, feedback, testing; its default list names deployment but allowedTransitions does not - a board-config inconsistency). Ended in `feedback` with the `**What I need from you:**` comment first. See taskmanager-5819-phase3-e2e-red-was-stagelane-vocabulary-reuse-plus-board3-merged-review-ends-in-feedback-deploy-wait.md.
- The `input_summary` gate needs the ask to be the NEWEST comment: the verdict comment had to go first (it satisfied the `comment` gate), the ask second.

## Residual edges named in the review (non-blocking)
- A lane with only a from-specific trigger gets a catch-all trigger wired on its first entry from elsewhere.
- On a board with partial phase rows, the PhaseName route skips phases that have lanes but no row.
- Confidence advance is "strictly SortOrder" only on boards without the canonical lane names.
