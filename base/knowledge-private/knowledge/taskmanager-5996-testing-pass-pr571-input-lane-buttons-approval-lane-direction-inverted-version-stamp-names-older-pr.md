---
title: TaskManager 5996 testing lane, second run - PASS on PR #571 (input-lane Approve/Reject), plus three things a tester should know: approval-lane buttons point the wrong way, the version stamp names the older PR, a failed board-level lane request blanks the whole board
source: JengoWork task 5996 (board 3), TESTING dispatch 2026-10-21/22 (agent-976fb4); change = <github-org>/taskmanager PR #571, merge 80d7e10b (build 871), live still v869 / 935e21cf
type: pattern
date_integrated: 2026-10-22
tags: [taskmanager, testing-lane, lane-aware-header, approve-reject, scratch-instance, board3-mirror, deploy-check, test-confidence]
relevance_to_jengo: A tester of a lane-UI fix can mirror the live board's lane data into a scratch board in one script, which is the only way to see the typed-lane behaviour without a human login; the same run exposed two pipeline facts (merged_in_version points at the first PR of a task, so the deploy check can pass on the wrong build) that decide whether a re-test ever sees the new code.
---

# Result

Scratch instance of develop 80d7e10b (backend build 0 errors, `tsc -b` + vite build clean). Focused tests: 218 pass / 6 fail, the 6 are the "quick lane actions (task 5440)" tests that are red on the parent be882a9c too. Full frontend suite: PR 1304 pass / 94 fail vs parent 1285 / 94, failing sets identical (zero diff on `(file, fullName)`), +19 passing tests. Real Chromium, 29 of 29 checks: `execute input` shows Approve / Reject / Send answer; Approve with an empty box records "Approved."; with a note "Approved: <note>"; Reject needs a reason ("Rejected: <reason>"); every click = one comment POST + one `/move`, one activity row; other phase and untyped default lanes behave the same; an input lane with `defaultTransitions=[]` renders both buttons disabled with "No way out of this lane is configured"; a failed panel lane-list request is retried after ~1 s and the buttons appear; three failures in a row still hide them. 390 px width fits all three buttons. `test_confidence` 30 -> 78 (below 80 on purpose: live lacks the build, approval-lane direction open, advance-hold and Jengo-resume not exercised), status left at `testing backlog` (implementation_confidence 72 holds it anyway). One evidence comment (31912), three screenshots attached.

# Recipe that worked: mirror board 3 into a scratch board (about 5 minutes once the build exists)

1. `GET /api/boards/3/swimlanes` and `/phases` with the vault key (read-only, 41 lanes, 12 phases) into json files.
2. Start the scratch API (PowerShell `Start-Process` with `ConnectionStrings__Default`, `ASPNETCORE_URLS`, `ASPNETCORE_CONTENTROOT` = the `TaskManager.Api` folder), `GET /api/auth/login` for the dev-user cookie, `POST /api/boards` to get a board.
3. With sqlite3 (API running is fine): delete that board's default lanes, insert `WorkflowPhases` rows, then `Swimlanes` rows (columns: Color, SortOrder, WipLimit, Automated, AutomationInstructions, LaneKind, Description, PhaseId, LaneType, PhaseName, Icon plus the three JSON columns), then rewrite `DefaultTransitionsJson` / `AllowedTransitionsJson` / `TransitionLabelsJson` with the id map. `GET /api/boards/<id>/swimlanes` on the scratch board then returns the same `laneType`, `executionMode` and transitions as live.
4. `POST /api/items` seeds tasks; a `review` phase lane also needs `implementationConfidence` (422 gate `implementation_confidence` otherwise). Create the tasks inside the test script so a re-run never reuses moved tasks.
5. Playwright: `service_workers='block'`, `PLAYWRIGHT_BROWSERS_PATH=C:/ms-playwright`. To fail the PANEL's lane request (not the board's), open the board first, then `page.route('**/api/boards/2/swimlanes', ...)`, then click the card. Aborting the first request on a direct task URL hits the BOARD's own request instead.

# Findings a tester should not miss

- **Approval lanes point the wrong way on board 3.** The header's Approve takes `transitions[0]`, Reject `transitions.at(-1)`. `execute approval` lists `[execute backlog, execute ready]`, so Approve sent the task back to `execute backlog` and Reject sent it to `execute ready`, which auto-advanced to `review backlog` (the ready-lane cascade). `prioritize approval` is ordered `[ready, backlog]` and is right. PR #571 does not touch it; PR #550 (destination by lane role, conflicting with develop) is the open fix, draft PR #599 the visual one.
- **`merged_in_version` names the task's first merged PR.** Task 5996 still carried version 850 / sha f0fa1a98 (PR #669, a no-op on typed board 3). The `[DEPLOY CHECK]` ("running 869, needs >= 850") passes on that stamp, so the pipeline treats the task as deployed while PR #571 (build 871) is not live. With multiple PRs per task, check the live `/api/version` sha against the merge commit you are testing, not the stamp.
- **A failed lane-list request at board load blanks the board.** When the first `/api/boards/<id>/swimlanes` request of a direct task URL was aborted, the page made no second request in 4 s: the toolbar rendered, the board body and the task panel did not (observed, BoardView code not read). PR #571 only added the retry to the task panel.
- **After Approve the full-screen panel moves on to the next card** ("1 of 5" in the lane list), so "header gone after approve" is the wrong assertion; assert on the task's lane and comments through the API.
- **Screenshot taken right after `fill()` shows Reject/Send still pale**: the buttons fade from opacity 0.45 to 1 over a short transition. Wait 500 ms before a visual check; computed style after the wait is opacity 1, Reject text rgb(220,38,38) on rgb(254,242,242).

# Routing

Pass but not all four scores >= 80 (intent 80, implementation 72, review 82, test 78): stay in `testing backlog`, no status PUT. Comment 31912 lists what a human still has to do: click Approve/Reject once on live after the deploy, decide whether Reject on an input lane should go to the same backlog as Approve, judge Reject's prominence.

# Connections

[[taskmanager-5996-testing-fail-pr669-fixes-untyped-lanes-board3-is-typed-input-lane-still-no-approve-reject-pipeline-autoadvanced-to-acceptance]] (the FAIL run this one follows), [[taskmanager-5993-testing-lane-nha-draft-column-pass-scratch-instance-my-attention-owned-is-not-a-waiting-item-login-double-goto-network-error]] (scratch-instance traps), [[taskmanager-5812-wf9-testing-lane-pass-on-scratch-live-lacks-merge-deploy-check-passed-on-stale-merged-version-691-vs-707]] (earlier case of the deploy check passing on a stale version).
