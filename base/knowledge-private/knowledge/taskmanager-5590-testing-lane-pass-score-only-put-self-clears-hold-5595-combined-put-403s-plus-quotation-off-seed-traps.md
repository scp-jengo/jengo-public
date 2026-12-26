---
title: TaskManager 5590 (restored Plan button) testing-lane PASS - a score-only test_confidence PUT self-clears the testing hold and advances to acceptance (task 5595), while score+status in one PUT is 403; plus four scratch-instance traps
source: JengoWork task 5590 (board 3), TESTING dispatch 2026-10-16/17 (agent-7801ff); fix = <github-org>/taskmanager PR #458, squash c12b30f; verified on develop bd0798c
type: pattern
date_integrated: 2026-10-17
tags: [taskmanager, testing-lane, advance-hold, 5265, 5595, confidence, playwright, scratch-instance, quotation-graph, sprints, plan-dialog]
relevance_to_jengo: A testing-lane agent that finds its task parked by a confidence hold (test_confidence < threshold) now knows the one request order that works, and the next tester of a sprint/plan UI change skips four seeding dead ends.
---

# Result

PASS, test_confidence 78 -> 84, task moved testing -> acceptance BY THE SERVER (see below). Upstream scores 90 / 88 / 80.
Evidence: scratch instance of origin/develop bd0798c (contains c12b30f), tsc clean, full frontend vitest 1070/1070
(TaskDetailPanel 171/171, the 4 new "Plan into a sprint" tests included), real headless Chromium 20/20. Live
tasks.a client project.com was still on b60da52 (`git merge-base --is-ancestor c12b30f b60da52` = false), so the deployed
site was NOT checked; that is the named human follow-up.

# 1. The hold, and the request order that works

The task arrived in `testing` with `advance_hold_stage=testing`, `advance_hold_reason="test_confidence 78 < threshold 80"`
(the previous session's honest 78 had parked it: "[CONFIDENCE] test_confidence 78 < threshold 80: parked for human approval").

- `PUT {"test_confidence":84,"status":"acceptance"}` -> **HTTP 403** `{"err":"this task is held for human approval (test_confidence 78 < threshold 80); agents cannot advance it until a human approves ... (task 5265)"}`.
  The 403 is a plain `{"err": ...}` refusal of the whole request (I did not re-GET between the two PUTs, so whether the score
  landed anyway is unverified; do not rely on it - send the score on its own).
- `PUT {"test_confidence":84}` alone -> 200, response already `status: acceptance`, hold fields null. `ConfidenceAutomationService.OnConfidenceSetAsync`
  (task 5595): a hold for THIS stage is self-clearable when the new score meets the threshold; it clears the hold, then runs
  `TryAdvanceAsync` (full gate cascade) and moves the task forward itself. No separate status PUT is needed or wanted.
- A hold for a DIFFERENT stage, or a score still below threshold, keeps the human in the loop (the code returns `Outcome.None`).

So: after an honest re-test lifts the score to the threshold, send the score ALONE and read `.status.status` off that PUT's
own response. Never bundle it with `status`. This corrects the older note
[[taskmanager-advance-hold-5265-403s-agent-forward-move-review-loops-until-human-clears-watchdog-4454]] ("raising your own
score does not clear the hold"), which predates 5595: that remains true for a score that stays BELOW threshold and for a
cross-stage hold, and writing a score you did not earn is still gaming the gate - the 84 here came from a 20-check browser run.

# 2. Scratch-instance traps hit while verifying the Plan button

1. **"Quotation off" needs the reconcile, not just the flag.** `UPDATE Boards SET QuotationEnabled=0` on the scratch DB left
   the `[quotation-graph]` policy rows in place: Plan still answered `blocked ... refined cannot move directly to planned (quote
   before planning ...)`. `PUT /api/boards/{id}/quotation` is 403 for the Development dev user (needs `MayOverrideDataGates`).
   The rows are removed by `TransitionGraphReconciler` at STARTUP, so after flipping the flag in sqlite restart your own
   scratch API (kill only its PID) and the fence is gone.
2. **Definition of Ready blocks Planned.** A task created through `POST /api/items` with scores but no description is refused
   by the plan call: `Definition of Ready not met for lane 'planned' - missing: Task has a description`. Send a `description` at
   create time (or `PUT /api/items/{id}` with `title` + `description`; `title` is required on PUT or you get a 400).
3. **A quoted Quotation Approval task**: set `QuotedCost` via sqlite (PUT `quotedCost` alone 400s on the missing title), then
   `POST /api/items/{id}/quote/confirm` -> 200; after that Quotation Approval -> Planned passes for the human dev user.
4. **The task URL opens a LANE QUEUE.** `/board/<pid>/task/<tid>` on a refined task renders "refined 1 of 1" with the detail on
   the right; after the task is planned the queue shows "No more tasks in refined" and the detail is gone. To assert the new
   state, re-open the task URL (it then shows lane `planned`, badge "Gamma - Planning", Remove, no Plan). Asserting immediately
   after the dialog closes sees the stale pre-refresh panel and gives a false FAIL.

Also, in the plan dialog the submit button AND the result dialog's close button are both `button.btn.primary`. After a blocked
outcome the dialog re-mounts as the empty pick-a-sprint form (task 5686, known, not caused by PR #458), so a script that
"closes the result dialog" by clicking `.btn.primary` actually clicks **Plan** again and fires a second POST. Close with the
Cancel button unless `.sprint-outcome-list` is present.

# 3. Two product observations (not defects of 5590)

- On Refined (stage "Refine") the row shows "Not in any sprint" + Plan only; the Add to sprint shortcut is Plan-stage-only
  (`sprintAssignable`), so the PR's unit test title "next to the Add shortcut" models the lane as stage Plan and is looser than a
  real board. The widened row condition is exercised for real by Quotation Approval AND by Refined (stage Refine) in the browser run.
- On a default quotation-on board a Refined task CANNOT be planned from this button (server rule); the reason is dropped by the
  dialog remount (5686). The button is still correct: it mirrors task 4489's behaviour.

# Connections
[[taskmanager-5441-conflict-resolved-squash-dropped-sibling-plan-button-trigger-dialog-stays-review-to-testing-comment-gate]] (what was dropped and why),
[[taskmanager-5594-sprint-label-testing-lane-pass-live-sha-predates-fix-task-detail-sprint-row-plan-lane-only-inline-edit-swaps-row-markup]] (same scratch-instance recipe, same stale-live finding),
[[taskmanager-review-live-verification-recipe-scratch-instance-dev-login-playwright-4773]] (base recipe),
[[taskmanager-5540-approved-hold-not-remembered-accepted-score-per-field-fix-pr344]] (the accepted-score side of the same service).
