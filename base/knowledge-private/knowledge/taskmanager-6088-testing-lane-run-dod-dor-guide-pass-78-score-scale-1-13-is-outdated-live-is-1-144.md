# Task 6088 testing-lane run: DoD/DoR guide PASS (test_confidence 78), one stale fact

Task 6088 (board 3, TaskManager) was tested 2026-10-21 as the independent testing-lane agent. The deliverable is `topics/jengowork-dod-dor.md` (commit b090b3c) plus the same file in the JengoKnowledge project `taskmanager`. The dispatch said `testing backlog`, but the card was already in `acceptance` (review ready -> testing ready -> deployed -> acceptance in about 2 s at 21:12Z, auto-advance). Result: PASS, `test_confidence` 78, one evidence comment (31886), no status move.

## What was checked and how (reusable for any doc deliverable)

- File on `origin/main` via `git show origin/main:<path>` (the shared knowledge clone is behind and diverged, never read from its working tree).
- Search: `GET /api/projects/taskmanager/search?q=definition%20of%20done%20jengowork` with `Authorization: Bearer <vault>`; hit 1 had `sourceTitle` `jengowork-dod-dor.md`, score 0.58.
- Chat: `POST /api/projects/taskmanager/conversations`, then `POST .../conversations/{id}/messages` (SSE, `{"content": ...}`), delete the conversation afterwards. Answers were assembled from `data:` lines.
- Facts: `GET /api/boards/3/dod-items`, `/dor-items`, `/stage-thresholds`, `/swimlanes` matched the guide row for row (done lane 43, quotation backlog 1631, plan ready 35, all thresholds 80).

## The one defect: the score scale

The guide (section 2.1) and the chat answer say `value` / `effort` / `urgency` use "1, 2, 3, 5, 8, 13". Live board 3 tasks carry 21, 34, 55 and 144, and `TaskManager.Api/Services/EstimateScale.cs` on develop lists `[1, 2, 3, 5, 8, 13, 21, 34, 55, 89, 144]` (task 1140 / 5261). The old 1-13 range came from the task-5989 score pass memory, which is a narrower scoring habit, not the API range. Fix is one line in section 2.1; the gates only require that the scores are set, so no gate text is affected.

Also missing from the guide's gate table: `sprint_plan_lock` (a task in a sprint cannot be moved back to an earlier phase) and `terminal_workflow` (leaving acceptance without acceptance only via Execute/Plan/Refine/Schedule/Prioritize). Both showed up in `get_available_actions` on the card itself.

## Scores on an auto-advanced card are not test scores

The 80s on `review_confidence` and `test_confidence` were written at 21:12:12Z by the acceptance step (task 5599 fills empty scores with the board threshold), not by a run. A tester must overwrite `test_confidence` with its own honest number; here the first real score is 78 (everything in the test steps passed, minus the stale scale and the unexercised gate-failure table).

Related: [[taskmanager-6041-testing-lane-fail-sprint-history-opens-on-plain-visit-oldest-first-mock-order-auto-advanced-to-acceptance]], jengowork-6088-dod-dor-guide-ticket-premise-wrong-planblock-no-dod-logic-80-is-autoadvance-not-dod-pr688-ran-in-parallel.md.
