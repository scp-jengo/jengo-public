---
title: TaskManager 6041 (sprint History collapsed by default) - testing-lane FAIL: a plain visit opens History because the oldest closed sprint is selected; a newest-first unit-test mock hid it; the pipeline auto-advanced the task to acceptance in 30 s
source: JengoWork task 6041 (board 3), TESTING dispatch 2026-10-21 (agent-a237f3); PR <github-org>/taskmanager #551 head 0cba52cd
type: pattern
date_integrated: 2026-10-21
tags: [taskmanager, testing-lane, sprints, playwright, scratch-instance, mock-order, auto-advance, board3]
relevance_to_jengo: Any tester of a "default state of X on the sprint screen" change, and anyone trusting a green unit test whose mock data is ordered differently from the real API.
---

# Result

FAIL, `test_confidence` 35, evidence comment 31877, three screenshots attached, task sent from `acceptance` back to `execute backlog`
(`invoke_action execute`, target lane 37, comment carried in the call). Upstream scores were intent 90 / implementation null / review 80.

# What failed (acceptance criterion 1)

The board's "Sprints" button opens `/board/{ref}/sprints` (no sprint ref). `SprintsView.loadSprints` then falls back to `list[0]`,
and `SprintsController` orders sprints by `Number` ascending, so `list[0]` is Sprint 1, a CLOSED sprint. The PR's rule "History opens when the
selected sprint is closed" fires on every normal visit: History open, Sprint 1 highlighted, URL rewritten to `/sprint/1`.
Reproduced on two seeded boards (with and without an active sprint). Live board 3 has 26 closed, 0 active, 8 planned, so it would expand 26 rows.
`/sprint/active` and `/sprint/2` behave as designed; manual toggle, Back and Forward are fine.

# Why the tests were green

`SprintsView.test.tsx` mocks the sprint list as `[active, closed]` (newest first); the real API returns oldest first. Rule: when a test asserts a
"default selection" or "default collapsed" behaviour, check that the mock has the same ORDER as the endpoint (the controller's `OrderBy`).
Same cause had been written down by the refinement of the sprint-screen redesign ticket before the PR was reviewed (comment 30981); review and the
pipeline still passed it.

# Pipeline traps seen on this run

- PR #551 was still OPEN and CONFLICTING with develop (2 files) while the task sat in testing: head 0cba52cd is a merge of PR #595 on the old base
  28aa8a2a; the implementer's local worktree held an unpushed `Merge develop` commit (26dfc7f7). Develop already had the redesigned sprint screen
  (PR #664) with a non-collapsible History group. Live was v869 / 935e21cf, which has none of it.
- The activity log shows `review backlog -> review ready` 20:42:45, `testing backlog -> testing ready` 20:43:04, `deploy backlog -> deployed` 20:43:17:
  the task reached `acceptance` about 30 s after the tester was dispatched, with nothing merged and test_confidence still null. Re-read
  `get_available_actions` (current_status) before routing; the dispatch-time status is stale within a minute.
- From `acceptance` an agent may use `execute` (back to execute backlog) or `back_to_plan`; `draft` is closed ("terminal_workflow"). The score
  PUT (`test_confidence`) needs no comment; `invoke_action` with `comment` posts the single evidence comment and moves in one call.

# Recipe that worked (no deploy needed)

Detached worktree on `refs/pull/<n>/head` (own `npm ci`, ~6 min on the loaded host), `dotnet build TaskManager.Api` (output is `bin/Debug/net10.0`,
not net9.0), `npm run build` (writes git-ignored wwwroot), start the DLL on a FREE port (5871 was already another session's instance and answered
with its own version - check `/api/version` sha equals the PR head before trusting results), dev login `GET /api/auth/login?returnUrl=/`, seed via
`POST /api/boards`, `POST /api/boards/{id}/sprints`, `.../start`, `.../end` (create -> start -> end gives a closed sprint; one active at a time).
The sprint screen exposes `data-testid="sprint-group-closed"` (the `<details>`), `sprint-info-bar`. The in-board "Sprint planning" tab is a different
view from the "Sprints" overview button (Flag icon, last `button.board-view-tab` containing "Sprints"). `/api/approvals` 403 is the known unrelated noise.
Kill only the recorded PID; remove the worktree when done.

See also [[taskmanager-5594-sprint-label-testing-lane-pass-live-sha-predates-fix-task-detail-sprint-row-plan-lane-only-inline-edit-swaps-row-markup]].
