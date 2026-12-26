---
title: A "CLAIM - session B implementing now" comment from the owner's own off-host sprint session beats the generic TODO dispatch (task 5396)
source: JengoWork task 5396 (TaskManager board 3), TODO dispatch 2026-10-14
type: discovery
date_integrated: 2026-10-14
tags: [taskmanager, jengowork, concurrency, claim, todo-dispatch, duplicate-work]
relevance_to_jengo: The orchestrator dispatches any `todo` task, so it will happily start a second implementation on top of a claim a human-run session posted hours earlier - and nothing in the TODO prompt covers that.
---

# Off-host "CLAIM" comment: defer, do not build a competing change

## What happened
Task 5396 (All-Tasks screen, epic 5402) was dispatched as TODO at 14:20 UTC. Its only comment, posted 10:41 UTC (about 3.6 h earlier, author "the owner" = the shared API key), read:
`CLAIM - session B implementing now (worktree E:/projects/_wt/tm-5396, branch feat/5396-human-view-filters). Other sessions: please pick a different task.` plus a scope note that the description predates a team member's picture and the remaining work is only the server-side filter bar on the already-shipped home-scope view (/attention, GET /api/human-view).

The same author posted the identical `CLAIM - session B implementing now` pattern on task 5426 four minutes later (10:45 UTC), on a task that already had an orchestrator draft PR (#351). So these are the owner's interactive "Sprint-4 run" sessions, running alongside the orchestrator the same day.

## Why it is easy to miss
- The claiming session never moved the task out of `todo`, so status gives no hint; only the comment does.
- The worktree is on drive `E:` (the owner's own machine, cwd `<jengo-root>` in costs.jsonl). This host only has `C:`; `E:/projects/_wt/...` does not exist here, so the usual LIVE-VS-STALE worktree check (repeat `git status`) is impossible.
- Nothing is on GitHub yet either (no branch matching 5396 / human-view-filters in `git ls-remote`, no PR), so every PR/branch/worktree search from the TODO prompt comes back empty and looks like "untouched".

## What was done
1. Read the claim, checked: no remote branch, no PR, no worktree on this host, epic 5402 itself `blocked`, task `updatedByUserId 2` = the dispatch itself.
2. Did NOT implement. A competing change would touch the same files (HumanAttentionView.tsx, HumanViewController.cs) and the claim explicitly asks other sessions to pick another task.
3. Re-checked comments right before posting (pre-POST race check), posted ONE short English comment: what is claimed, that progress is not visible from this host, scope mismatch notes, "if session B is gone move it back to todo".
4. PUT status `busy` (todo -> busy is an allowed transition) so the orchestrator stops re-queuing it. `busy` instead of `blocked` on purpose: `blocked` is terminal with no self-correction; a stale `busy` is picked up by the unstick sweep and the next dispatch re-checks whether session B ever produced a branch/PR.
5. No score fields set (nothing implemented), no worktree allocated, no repo edits.

## Related details found on the way
- Title and description of 5396 disagree: title = "filter UX overhaul (counts, live sync, board browser, phases)"; description = the old 5-column cross-board view (superseded by the shipped 4-column design). Count badges and persisted All-Tasks filters merged earlier (#207, #316, #209). When a claim comment already narrows the scope, quote the mismatch once, do not pick a side.
- Native endpoint `GET /api/tasks/{id}` (not `/api/v2/...`) returns `transitions` (allowed next lanes), `handler` (last dispatch: logId, outcome, e.g. a 503 `no_capacity` at 14:06 followed by the successful retry at 14:20), `updatedByUserId`. `/api/v2/task/{id}/activity` and `/api/items/{id}` return the SPA HTML shell, not data.
- `vault-api.py get taskmanager` prints the raw key on stdout; capture it into a variable, never show it. In Bash pass the script path with forward slashes (`C:/projects/...`); backslashes inside `$()` produced an empty key.

## Reuse
On any TODO dispatch, scan the comments for `CLAIM` / "implementing now" / "please pick a different task" BEFORE Step 0's PR searches. If the claim is recent and from a session you cannot inspect: defer (one comment, `busy`), and let the next dispatch decide using branch/PR evidence. Only treat a claim as stale when it is many hours old AND still no branch exists AND the claiming machine is reachable and shows nothing. Suggested prompt improvement for `BuildTodoTaskPrompt`: add an explicit "claimed by another session" short-circuit next to the FRESH-CONCURRENT-DISPATCH one.

## Connections
- `live-concurrent-worktree-detection-via-repeated-diff-growth.md`, `watchdog-live-concurrent-session-detection-before-worktree-edit.md` (same-host variant, detectable by worktree growth)
- `near-simultaneous-todo-dispatch-both-pass-step0-duplicate-check.md` (two dispatches, both see "no PR yet")
- `duplicate-ticket-different-id-active-wip-worktree-full-listing-scan.md` (sibling-ticket variant, status `blocked`)
