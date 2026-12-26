# TaskManager 6022 review: PR #667 own new test fails ("quotation approval" is a quote card), approval-card Reject lacked a required reason

Date: 2026-10-21. Board 3 (Jengo Work), task 6022 "Approve/reject buttons: make clearly visible on tasks needing approval". Review-lane dispatch that arrived with the TODO template.

## What happened
- The execute session of 6022 died after opening draft PR #654 (bootstrap commit only; its real work stayed uncommitted in `C:\projects\taskmanager-6022`: `AttentionCardTargets.cs` plus two test files, +344 lines). A second session, on the `owner` account, opened PR #667 (branch `task/6022`, 288 added lines) two minutes before the human moved the task `execute backlog -> review backlog`. The dispatch prompt still said "TODO", the description was the review role text, the live status said review backlog: read the live status first.
- Review done in a detached worktree of `refs/pull/667/head`. Verdict CHANGES REQUESTED, `review_confidence` 90, task PUT to `execute backlog` (200, no gate, after the comment). Draft #654 closed as superseded (own account, branch kept).

## Findings worth reusing
1. **Test fixture trap.** `HumanViewController.ApprovalKindOf` classifies a lane NAMED `quotation approval` (or the refinement graph's `quotation`) as kind `quote`, `prioritized` / `schedule backlog` as `schedule`, accept-obsolete as `obsolete`. Only other typed `human-approval` lanes are the generic `approval` kind. A test for the generic approval card must create its own lanes (`POST /api/boards/{id}/swimlanes` with `laneType` human-approval / ready / backlog AND `phaseName` "Execute", otherwise the lane has no stage, no chip and is not in the view). The PR's new API test seeded `quotation approval` and failed with `Expected "approval", Actual "quote"`; its test plan boxes were all unchecked, so it was never run.
2. **Prove the logic separately from the test.** A throwaway probe test (typed lanes + decision lane, reverted afterwards with `git checkout -- <file>`) passed, so the server rule was right and only the fixture was wrong. Say which of the two is broken in the review.
3. **Evaluate a lane rule on live data.** `GET /api/boards/3/swimlanes` returns `allowedTransitions`, `laneType`, `phaseId`, `sortOrder`; a 30-line script applying PR #667's rule and PR #550's `laneHeaderTargets` to every `human-approval` / `human-input` lane showed they agree on all 6 live approval lanes (the "explicit list on every live lane" fact is why the empty-list fallback was a should-fix, not a blocker).
4. **A reason is not server-enforced inside one phase.** `BackwardTransitionMap.IsTypedPhaseBackStepAsync` only demands a reason comment for a move into an EARLIER phase; approval -> backlog of the same phase is sideways, so a Reject with an empty reason succeeds silently unless the dialog blocks it. The task's "Reject asks for a reason" has to be a UI rule.
5. **Baseline red test.** `git checkout origin/develop -- frontend/src` inside the PR worktree, run the same vitest file, then `git checkout HEAD -- frontend/src`: showed the one red test (`in-context intervention ... without a selector`) fails identically on develop (80/81 there, 85/86 with the PR). Do not charge it to the PR.
6. `api.transition` is typed `req<void>`; the endpoint can answer 202 `pending_approval`, which the optimistic-hide path then treats as success. `approveObsolete` has a guard for it; flagged as nice-to-have.

## Traps hit
- `MSYS_NO_PATHCONV=1 git clone ... /c/jengo/projects/kn-X` creates the clone under `C:\c\jengo\projects\kn-X` (native git reads `/c/` literally). Use a Windows path (`C:/...`) or drop the variable. Other sessions have left `C:\c\projects\jengo\kn-5955-clone` and `C:\c\temp` from the same slip; remove only your own.
- The npm install for a fresh worktree took ~5 minutes; a background `( ...; echo DONE ) &` chain reported "completed" immediately, poll for the marker line instead.

## Left
Execute session to fix: rewrite the API test on a generic approval lane (+ decision, null, HOME-scope cases), require a reason for Reject on the approval card, follow PR #550's rule for empty allowed-transitions. The uncommitted work in `C:\projects\taskmanager-6022` is a competing implementation; compare before reusing.

Related: [[taskmanager-board3-agent-finish-move-is-execute-ready-not-review-5972]], [[taskmanager-board3-list-endpoint-is-100-per-page-scan-all-pages-before-calling-duplicate-6022]].
