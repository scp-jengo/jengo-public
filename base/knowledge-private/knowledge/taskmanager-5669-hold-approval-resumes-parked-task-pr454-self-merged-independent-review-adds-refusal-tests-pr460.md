# TaskManager 5669 - approving a confidence hold on a parked task resumes it (PR #454), independent review after the author self-merged

Date: 2026-10-16. Board 3 (JengoWork / TaskManager). Related: 5540, 5522, 5546, 5666, 5670, 4967 (the incident), 5382 and 5642 (same "review dispatch after merge" shape).

## What PR #454 does (reviewed, correct)
- `ConfidenceAdvanceService.OnHoldApprovedAsync`: a hold whose task sits in a stage-less parking lane (`BackwardTransitionMap.IsParkingLane`: feedback, blocked, plan blocked, needs input, prioritization input, feedback-kind lanes) used to return silently. Now it resumes: the lane to return to is the from-lane of the newest `TransitionEvents` row that left a stage lane (nothing stored), the hop runs the full `WorkflowActionService.EvaluateGatesAsync` cascade as the approving human, then the same forward move a stage-lane approval makes (`TryAdvanceAsync`, byHuman). A refused gate = `Outcome.Stayed` + one comment naming it; the accepted score (written by `ResolveAdvanceHold` before the call) stands, so sweeps never re-hold.
- `VerifyGateService.CheckScores(..., parkedResumePastIntake)`: gate 1 (value/effort/urgency/intent) is skipped when the move leaves a parking lane AND the transition history shows the task ever touched a progress-kind lane. Wired into 5 call sites (Move, MoveToBoard, v2 status PUT, TasksController.Transition, `EvaluateGatesAsync`). A task born in the parking lane keeps the 422.
- Frontend: `advanceHoldOutlook(laneName, holdStage)` returns advance / resume / stay for the banner and the attention card; lane vocabulary is duplicated client-side (hint text only).

## Review facts worth reusing
- The default test template (SwimlaneTemplatesTestFactory board) has NO "needs input" lane. Intake-kind parking lane there = "prioritization input"; "blocked" is inprogress-kind, "feedback" is review-kind. Tests that need the real 4967 lane name cannot use it.
- Forcing a gate refusal in an API test: insert a `TransitionPolicy` row with `Policy = Forbidden` for the exact (from, to) lane pair, then approve; the comment reads "blocked by the policy gate". `ConfidenceMonitorBackgroundService.RunOnceAsync` is the sweep to call twice to prove "no re-hold, no repeat comment".
- Probe technique that avoided waiting on a 10-minute full suite: a second detached worktree of the same PR head, a throwaway test class copied from the PR's own helpers, built and run there while the full suite ran in the first worktree (never build in a worktree whose suite is still running - the test DLL is locked/overwritten).
- Timings on this host under load: clean build 15 s, full backend suite 2692 tests = 10 min, `npm ci` 4 min, full vitest 1066 tests = 2 min.

## The review-dispatch shape (third time this week)
The author session (the owner account, "orchestration self-review exception") moved busy -> review at 21:30:42Z, self-merged at 21:31:49Z, then moved review -> testing -> acceptance and set all four confidence scores. The REVIEW dispatch arrived afterwards. The terminal-status rule (no re-review, no status change) is right for status; it does not forbid independent verification of the merged tree. What the fresh context added: (1) tests for the done-when bullet "a refused resume leaves the approval standing and names the gate" that the PR had none for (PR #460, tests + replacement of the stale "(in progress) / Verified: not yet" AGENT_PROGRESS entry the squash left on develop), (2) review_confidence from a different context (84 -> 82; the 84 was the author's own).

## Residual design notes (non-blocking, named in the ClickUp comment)
- Intake exemption is keyed on "ever past intake", any target lane, any actor - broader than "back to the lane it was parked from".
- The resume hop does not run `DeployVerificationService.OnLaneChangedAsync` / `FillMergedVersionAsync`; only matters when the parked-from lane is deployment or testing.
- Approve text is a static "(gates permitting)" hint, not the actual destination or refusing gate.

See also: taskmanager-5466-pr327-merged-before-todo-dispatch-sibling-session-claimed-it-board3-has-no-backlog-status.md, terminal-status-requeue-misfire.md.
