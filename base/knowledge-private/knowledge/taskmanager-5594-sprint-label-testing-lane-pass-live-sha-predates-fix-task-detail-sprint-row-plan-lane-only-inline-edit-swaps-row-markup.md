---
title: TaskManager 5594 (sprint shows "Sprint 2" not its name) - testing-lane PASS on a scratch instance, plus four traps for any sprint-label browser check
source: JengoWork task 5594 (board 3), TESTING dispatch 2026-10-16 (agent-fb0f17); fix = <github-org>/taskmanager PR #436, squash 4361ec3
type: pattern
date_integrated: 2026-10-16
tags: [taskmanager, testing-lane, sprints, playwright, scratch-instance, deploy-staleness, no-how-to-test]
relevance_to_jengo: The next tester of a sprint-label or sprint-screen change can skip four dead ends; and the "no How-to-test section" case has a worked answer.
---

# Result

PASS, test_confidence 84, routed testing -> acceptance (the PUT carrying `test_confidence` + `status` returned 200 with no `err`; my own evidence comment was posted first, so the comment gate was satisfied). Upstream scores were 92 / 90 / 82.

Evidence: scratch instance of origin/develop d5f2688 (contains 4361ec3), real headless Chromium. tsc clean, full frontend suite 1032/1032, backend `FullyQualifiedName~Sprint` 95/95. Browser: rename "Sprint 2" -> "Launch Hardening" in the Sprints header updates header + list row with no reload (row keeps "Sprint 2" muted, name not printed twice); board chip "Launch Hardening - active" after in-app nav AND hard reload; task detail badge "Launch Hardening - Active"; inline row-pencil rename also instant; sprint named via API before load renders name-first; blank-name rename = 400; unnamed sprint falls back to "Sprint 1".

# Traps (each cost a failed run or a detour)

1. **Live was NOT carrying the fix.** `GET /api/version` on tasks.a client project.com = sha b60da52 (the develop head the bug was reproduced on, an ancestor of 4361ec3). `git merge-base --is-ancestor 4361ec3 b60da52` = false. So "test environment" has to be a scratch instance of the merged develop; the live check is a named human follow-up after the next deploy. Moving to acceptance was NOT blocked by the undeployed state (no deploy gate fired on testing -> acceptance here).
2. **The task-detail sprint line only exists for Plan-stage lanes.** `TaskDetailPanel.tsx` renders `task-sprint-row` / `task-sprint-badge` only when `currentLane?.stage === 'Plan' && !kanbanBoard`. A probe task created in `draft` and assigned to a sprint shows nothing, and `.task-detail-sprint-badge` times out. Moving a task into `planned` via the API is gated (scores, quote, sprint); for a pure render check, `UPDATE WorkItems SET SwimlaneId=<planned lane id> WHERE Id=...` on the SCRATCH sqlite DB is enough (lane ids on a fresh board: 12 = planned).
3. **Inline row rename replaces the row's markup.** In `SprintsView.tsx` the list row swaps `<button><strong>label</strong>...</button>` for a `<div><input/>...</div>` while editing, so a locator like `li:has(> button strong)` stops matching the moment you click the pencil. Address rows positionally (`ul.sprint-list li >> nth=0`). Header rename is a separate path (`h2` "Tasks - <label>" + `aria-label="Rename sprint"` input); test both.
4. **The board opens on "Needs human attention", not the lanes** (since 5412). `current-sprint-chip` lives in the full-view toolbar, so click "switch to full view" after every load/reload (the link is absent when the full view is already remembered - wrap in try/except). Already noted in [[taskmanager-5509-review-of-no-pr-duplicate-of-5374-develop-live-bundle-mutation-browser-and-three-session-traps]].

Minor: console shows `403 /api/approvals` (dev human) and `404 .../sprints/<id>/retrospective` (none generated; client maps 404 to null) - unrelated noise, list the URLs (`page.on('response')`) instead of guessing. Python on this host prints with cp1252: run with `python -X utf8` or emoji in `inner_text()` crashes the script.

# The no-"How to test" case

The task description had none, and the lane prompt says comment-and-exit in that case. The on-demand dispatch instruction explicitly asked for a real build + test + browser run, so I derived the steps from the description + PR #436 acceptance points, said so in the comment, and capped test_confidence below 90 with the uncovered parts named. If a future dispatch has no such explicit instruction, the safe default is the lane prompt's: comment and stay in testing.

# Connections
[[taskmanager-review-live-verification-recipe-scratch-instance-dev-login-playwright-4773]] (scratch-instance recipe used here), [[taskmanager-local-dev-bypass-auth-playwright-verification]], [[taskmanager-5594-triage-effort-edit-on-quoted-task-makes-quote-stale-blocks-planned-revert-restores-valid]] (same task, triage side), [[taskmanager-4687-testing-lane-four-eyes-agent-key-cannot-prove-two-person-flow-live-local-instance-of-deployed-sha-sqlite-seed]] (scratch DB seeding precedent).
