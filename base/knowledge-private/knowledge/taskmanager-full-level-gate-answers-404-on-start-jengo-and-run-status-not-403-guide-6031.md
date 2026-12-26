---
name: taskmanager-full-level-gate-answers-404-on-start-jengo-and-run-status-not-403-guide-6031
description: "A TaskManager API key below Full gets HTTP 404 (not 403) from Start Jengo / get_jengo_run_status; only status moves answer 403 'requires the full permission level'. The MCP connector rewrites the 404 into 'not found, not accessible, or lacks full'. A setup guide that promised a 403 for the run-status check was sent back (task 6031, PR #596, 2026-10-22)."
metadata:
  type: discovery
  task: 6031
  date: 2026-10-22
---

**Context:** review of PR #596 for JengoWork task 6031 (docs/connect-jengo.md, the "connect your Jengo to JengoWork with an API key" guide, slice A). The task reached me as a TODO-template dispatch while it sat in `review backlog`; that is a review job (same shape as task 5993).

## What a key below Full really sees (traced per endpoint, 2026-10-22)

Level enforcement for a board-scoped key lives only in `BoardAccessExtensions.HasBoardLevelAsync` (key scope board + `Rank(KeyScopeLevel) >= required`); the caller sees whatever the endpoint does with a `false`:

| Action | Controller | Answer for a Read / Read + comment key |
|---|---|---|
| Status move, assignee change | `ClickUpV2Controller` (~L596-601), `BoardsController.RequireFullAsync` | **403** `This action requires the 'full' permission level on the board` |
| Start Jengo (`POST tasks/{id}/dispatch`), task chat, `GET tasks/{id}/run-status` | `TaskChatController.AccessibleItemAsync` returns null | **404** (`NotFound()`) |

The MCP connector (`mcp-server/index.js`, start_jengo ~L1376, get_jengo_run_status ~L1419) rewrites that 404 into `Task N was not found, is not accessible to this key, or the key lacks the 'full' permission level on its board`. So `running: false` proves Full, but a Read key does NOT produce "a 403 about the 'full' level".

## Why it slipped through

An earlier refinement pass "verified" the guide's 403 claim by finding the 403 text in `BoardsController` and the connector (grep), not by following the specific tool (`get_jengo_run_status`) to its endpoint. The text exists, but on a different path. The task's own "How to test" step 3 repeated the claim, so a human tester would have failed it.

## How to apply

- Docs, test plans and error tables that quote an error for a lower-level key: trace per endpoint/tool (`AccessibleItemAsync` vs `RequireFullAsync` vs `HasBoardLevelAsync` inline). Never generalize "403 full" across tools.
- The guide fix is small (check 3 and the troubleshooting row), but the PDF has three copies that must stay equal: repo `docs/connect-jengo.pdf`, the task attachment, and `guides/connect-jengo-to-jengowork.{md,pdf}` in this repo.
- A fresh worktree of taskmanager needs `npm ci` in `frontend/` (~4 min): a junction to the base repo's `node_modules` fails vitest at startup (`@tailwindcss/vite` missing), because the base checkout's lockfile differs from develop's. Remove such a junction with `cmd //c rmdir`, never `rm -r`.
- Board 3 send-back recipe is unchanged: verdict in the `comment` of `invoke_action execute` (lane 37), review_confidence left unset ([[feedback-send-back-review-low-review-confidence-becomes-ceiling-for-reviewer-rereview]]); a reviewer cannot request changes on a PR authored by the same GitHub account, so use `gh pr review --comment`.

Related: [[taskmanager-board3-failed-review-back-step-needs-in-call-comment-no-todo-status-5993]].
