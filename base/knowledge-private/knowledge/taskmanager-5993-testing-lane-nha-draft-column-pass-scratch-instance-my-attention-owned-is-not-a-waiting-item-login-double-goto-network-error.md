---
title: TaskManager 5993 testing lane - NHA Draft column PASS on a scratch instance of the merge commit; three tester-side traps (My attention "owned", language override, login double goto)
source: JengoWork task 5993 (board 3), testing-lane dispatch 2026-10-21 (agent-019785); change = <github-org>/taskmanager PR #684, squash 6801e80d
type: pattern
date_integrated: 2026-10-21
tags: [taskmanager, testing-lane, scratch-instance, playwright, needs-human-attention, draft-column, test-script-pitfalls]
relevance_to_jengo: A tester script can report false product failures; these three are cheap to avoid and each one looks like a real regression at first sight.
---

# Result

Live ran sha 26a1cd97 (v831), the merge is v836 and not an ancestor, and live `/api/boards/3/human-view` had no `draft` key in `columns` - so the change was tested on a scratch instance of 6801e80d (build, `dotnet <Api.dll>` on port 5993, throwaway SQLite, `vite build` into the Api's wwwroot, node_modules junction from a worktree with a byte-identical package-lock). 51 own checks passed (API + real Chromium 1920..390 px, home scope `/attention`, column filter, Dutch, moves into/out of the draft lane). Red tests: backend 2 and frontend 1 are red on the parent 26a1cd97 too (parent has 4 red frontend; the PR fixes 3). `test_confidence` 82, comment 31797, task left in testing backlog because `intent_confidence` was 70 (< 80): the lane rule needs all of intent/implementation/review >= threshold, so intent counts, not only implementation and review.

# The three traps (each produced a FALSE FAIL in my first run)

1. **My attention is not a "waiting" list.** `/api/my-attention` has an `owned` section listing every assigned task as label `fyi`, `waitKind: null`, whatever its lane. A draft assigned to the tester shows up there; that is not the regression the first review round found. The right assertion is `actionCount` unchanged, the task in none of `needsInput/blocked/review/acceptance/stale`, and profile `waitingOnThem.total` unchanged - plus a control: an assigned task in another lane shows the same `fyi/null` row.
2. **Language.** Setting `localStorage['taskmanager.language']='nl'` does nothing: `App.tsx` applies `me.language` after `/api/auth/me` loads. Use `PUT /api/auth/language {"language":"nl"}`, reload, and reset to `en` afterwards.
3. **Login double goto.** `page.goto(/api/auth/login)` redirects to the SPA, which starts its shell requests (`/api/auth/me`, `/api/approvals`, notices); an immediate second `page.goto(board)` aborts them and the app logs `console.error: Network error - connection lost` (`NetworkError` in api.ts, plus `requestfailed ERR_ABORTED`). It is a test artifact. Let the login page reach `networkidle` before navigating, and clear the collected errors afterwards. The one expected failing request on a dev (non-admin) session is `GET /api/approvals` 403 (shows as a generic "Failed to load resource" console line).

# Smaller facts worth reusing
- The dev-user default board's draft lane is named `draft` (type backlog) and the draft-stage hand-off lane is `ready` (type ready; `draft ready` on live board 3). `IsDraftLane` keys on type backlog + Draft stage, so a task in the hand-off lane must NOT show in the Draft column - good negative check.
- Default-template lanes have empty `allowedTransitions` on a fresh scratch board, yet `POST /api/items/{id}/move` (human session) moved draft -> ready and soon -> draft without a gate; live board 3 has draft -> draft ready.
- `PUT /api/v2/task/{id}` with `test_confidence` (+ `test_confidence_reason`) returns the task with the score echoed and no status change - the safe way to record a score while the task must stay in testing.
- At a 1600 px window WITH the sidebar the 7 columns wrap to two rows (auto-fit, min 220 px): that is layout by design, flag it for a human rather than failing it.
- Removing a worktree that holds a node_modules junction: `cmd /c rmdir <junction>` first, then `git worktree remove --force`; the removal of a built tree can take minutes on this host.

# Connections
[[taskmanager-5972-testing-lane-run-pr549-pass-test-confidence-80-stayed-testing-backlog-impl-review-below-80]] (same lane, same stay rule), [[taskmanager-5993-review-round2-pr684-merged-develop-moved-again-keep-ours-diff-proof-testing-backlog]] (the review of the same PR). Scratch-instance recipe: knowledge/taskmanager-5812-wf9-testing-lane-pass-on-scratch-live-lacks-merge-deploy-check-passed-on-stale-merged-version-691-vs-707.md.
