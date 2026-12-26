# Testing-lane PASS on board 3: `testing ready` lands in `deploy backlog`; prove "the monitor never undoes a human edit" with a live sweep contrast

Task 5447 (human-editable confidence scores, PR #438 merged 13d0fe1, live build 748 = develop 73fd619), tester dispatch 2026-10-20. Companion to the stay-rule doc `taskmanager-5972-testing-lane-tester-run-stay-rule-below-80-throwaway-admin-key-nonadmin-reveal-gap.md`.

## Routing when everything is green (the case the 5972 doc did not cover)
- The testing prompt says "move to acceptance when tests pass and all four scores >= threshold". Board 3 has no direct hop: lane 41 `testing backlog` allows only 37 (rework) and 1774 `testing ready` (read `GET /api/boards/3/swimlanes`).
- Order that worked: (1) PUT `{"test_confidence":85}` alone and read the echo (other scores unchanged), (2) post the ONE evidence comment, (3) PUT `{"status":"testing ready"}` once. The status PUT answered 200 with `status = deploy backlog`: `testing ready` (human-mode ready lane) auto-advances into lane 1633 `deploy backlog` (automatic). Read `.status.status` off the PUT response; do not expect the word "acceptance".
- Upstream scores were intent 90 / impl 82 / review 85, so test_confidence >= 80 was the only gate. `human_acceptance` (here `tested_accepted`) is never touched by a tester.

## Proving the confidence monitor leaves human edits alone, live
- The monitor (`ConfidenceMonitorBackgroundService`) sweeps every `Confidence:CheckIntervalSeconds` (default 300 s), delay first. On a throwaway server the sweep times show in `WorkItems.UpdatedUtc` of held items (here 10:31:17, 10:36:17).
- Contrast pair, same board, same lane `todo`: a task whose low score was set by an AGENT (intent 60) got `AdvanceHoldStage = 'prioritize'` at the sweep; tasks whose low scores were set by a HUMAN through the UI (implementation 41, test 0, intent 65) stayed in `todo` with no hold across two sweeps. That is the AcceptedConfidenceScores contract observed end to end, not just in the unit test.

## Cheap permission matrix without extra logins
- Insert users + `ApiKeys` rows straight into the throwaway SQLite (token `tm_` + hex, `TokenHash` = SHA-256 hex UPPERCASE), with `ScopeBoardId` + `ScopeLevel` in `read` / `create_comment` / `full`. Result for a score write (`PUT /api/v2/task/{id}`): read -> 403, create_comment -> 403, full -> 200 with the person flag. An agent user (`IsAgent=1`, subject `agent:...`) gets the 403 "agents cannot raise ..." only on a human-set field; a multi-field agent write with one illegal raise saves nothing.
- Unscoped keys get the transport-level admin shortcut, so an agent key could also PUT the board's manual-approval default (same Full rule as stage thresholds).

## Playwright traps in the task detail (frontend 73fd619)
- `.task-detail-scores` exists twice and its first `.score-item` is a hidden priority score ("1.00"): select score items by label text (`has_text='Intent'`), never by index.
- `[data-testid="jengo-details"] summary` matches two elements (the nested "Advanced" one): use `summary.task-detail-jengo-summary`.
- The default board view (`/board/<id>`) does not list intake tasks; open `/board/<id>/full` before clicking a freshly created intake task.
- Clicking "empty space" to blur an editor: click `.task-detail-jengo-body` at (4,4); `.task-detail-scores` is not clickable (hidden duplicate).

## Findings left for a human (not defects of the stated acceptance steps)
- Admin skip-to-done (`WorkItemsController` ~line 2084) writes 100 to all four confidences without setting the `*ConfidenceByHuman` flags, so a human shortcut shows robot icons. The drag-and-drop `GateBlockedDialog` has no `assumedConfidence` pre-fill (only the workflow action dialog uses the board default). Neither was exercisable with the non-admin dev user.

Related: [[taskmanager-5972-testing-lane-tester-run-stay-rule-below-80-throwaway-admin-key-nonadmin-reveal-gap]], [[taskmanager-5447-accepted-task-moved-back-by-human-without-note-fire-retry-label-is-the-replay-not-the-mover]].
