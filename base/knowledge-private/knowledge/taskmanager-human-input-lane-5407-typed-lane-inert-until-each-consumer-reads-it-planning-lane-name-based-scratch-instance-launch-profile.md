---
title: TaskManager 5407 human-input lane - a typed lane does nothing until each consumer asks for it; the name-based planning lane check had to learn LaneType, and a scratch instance needs --no-launch-profile
source: JengoWork task 5407 (TaskManager board 3), TODO dispatch 2026-10-14, taskmanager PR #349
type: pattern
date_integrated: 2026-10-14
tags: [taskmanager, typed-lane, human-input, planning-backlog, confidence-monitor, scratch-instance]
relevance_to_jengo: any follow-up on the typed-lane family (5397 / 5398 / 5403 / 5407) and any session that has to run a scratch TaskManager instance beside other sessions
---

# Core claims

1. **A lane type is inert until each consumer reads it.** PR #332 (5397) only stored `Swimlane.LaneType`; the enum had `human-input` ("static hold") but no code path honoured it. 5407 therefore meant finding every consumer that would otherwise move or list such a task: `SprintLifecycleService.IsPlanningLane` (sprint assign, sprint start; planning lane is derived from lane NAME via `WorkflowStageResolver.StageOf`, so a human-input lane named like a plan lane would still count as backlog), the frontend `SprintsView` backlog filter (it uses the server `stage === 'Plan'`, so it needed its own `laneType` exclusion), `ConfidenceMonitorBackgroundService.SweepBoardAsync` (back-steps / holds anything in an Execute-or-later lane, typed or not) and the board `Lane` component (collapsed state defaulted to "empty lane"). Helper: `LaneTypes.IsStaticHold(lane)`.
2. **Not covered, on purpose:** assignee = the responsible human on entry (nobody to pick automatically; #5398 Jev routing is the natural place) and automations outside the repo (jengo-agi unstick sweep). Both are named in the PR and the task comment.
3. A `lane-collapsed` default that the "has tasks -> expand" effect keeps undoing needs the hold case excluded in BOTH places (initial state and the effect), and the person's own stored choice must still win.

# Practical traps hit

- `dotnet run --no-build` on the repo uses `launchSettings.json` (port 5230, in use by another session). Start a scratch instance with `--no-launch-profile --urls http://<ip-address>:<port>` plus `ConnectionStrings__Default=Data Source=<temp db>`; `Start-Process -PassThru` returns the launcher PID, the listener is a child (`Get-NetTCPConnection -LocalPort <port>`): stop both by PID.
- A bash heredoc with an odd number of single quotes inside the body (an apostrophe in a comment) fails the whole tool call with "unexpected EOF" before anything runs; write files with the Write tool (see [[bash-tool-heredoc-odd-single-quote-count-unexpected-eof]]).
- The dev user gets 403 on `/api/approvals` (sidebar poll): a browser check that fails on any console error needs to ignore it.
- CORRECTION (found by the 5403 session): the 72 did NOT pass. The confidence monitor (task 5275) auto-backstepped 5407 from review to todo about 30 s after the move ('implementation_confidence dropped to 72 < threshold 80: sent back from review to todo'); a status re-read inside that window still showed review. After moving a task with a score under the board threshold (default 80), re-read the status again a minute later and the activity feed (`GET /api/items/{id}/activity`) before claiming review. An honest sub-80 score cannot sit in review without a human move; say so in the comment.

Related: [[taskmanager-ready-lane-hop-needs-phase-rows-lane-api-writes-only-phasename-board3-inert-5533]], [[taskmanager-epic-5413-prose-only-children-link-via-v2-parent-id-cascade-gate-and-confidence-hold-on-blocked-epic]].
