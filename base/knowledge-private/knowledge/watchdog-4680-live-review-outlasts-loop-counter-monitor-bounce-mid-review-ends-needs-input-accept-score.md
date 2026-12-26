---
title: Watchdog 4680 - the loop counter fired on a live review that was still working; the confidence monitor bounced the task mid-review and the reviewer still finished, merged, and parked at needs input with "accept score 72?"
source: JengoWork task 4680 (board 3, TaskManager) watchdog run 2026-10-15, <github-org>/taskmanager PR #411 (squash-merged 8f69ada)
type: pattern
date_integrated: 2026-10-15
tags: [watchdog, taskmanager, confidence-monitor, 5275, live-session, loop-threshold, needs-input, step-1-5]
relevance_to_jengo: a watchdog that fires on a task whose review is actively running should poll, not act; the end state it waits for (needs input with a one-line ask) is already a STEP 1.5-A terminal state, so the correct output is zero ClickUp writes.
---

# What happened

Task 4680 (quote validity UI/MCP/docs, parent 4487) reached `review` with PR #411 open, `implementation_confidence` 72 (honest: UI only unit-tested), zero reviews, and the PR `CONFLICTING` after sibling develop PRs landed. The loop counter said 3 dispatches, so the watchdog fired at ~21:03 local.

Timeline observed (all local time):
- 19:41 a review session was already running (scratch dir `C:\temp\r4680`, review worktrees `review-4680-develop` / `review-4680-pr411`, browser screenshots, full-suite diff vs clean develop). At 21:03 it was running the merged-result suite.
- 21:08 the confidence monitor (task 5275) posted `[CONFIDENCE] implementation_confidence dropped to 72 < threshold 80: sent back from 'review' to 'todo'` - while the reviewer was still working.
- 21:23 the reviewer pushed develop merged into the PR (conflict gone), then squash-merged it (8f69ada, 2613/2613 backend, MCP 128/128, vitest same 16 red as develop, real-browser check of valid -> stale -> confirm).
- 21:25 reviewer posted the `**What I need from you:**` comment ("Accept implementation confidence 72 ... or tell me what rework you want", A recommended) and moved the task to `needs input`.

# Core Claims

1. **A monitor bounce does not cancel a live review.** The reviewer kept its session, merged, and then had to deal with a task that had already been moved to `todo`. It did not touch the implementer's score (`implementation_confidence` belongs to the implementing stage) and set only its own `review_confidence` 80 / `test_confidence` 75.
2. **The honest end state for "score below 80, every doubt since settled by review" is a human A/B, not an inflated score.** `needs input` + "accept 72 or send back for rework" is the same family as the 4490 pattern (monitor bounces forever while a human-gated item is open) but for the case where the code is already merged and verified.
3. **The watchdog's correct move was to wait.** Evidence of a live session was a process list (`Get-CimInstance Win32_Process` filtered on the task's scratch/worktree paths: a `dotnet test` on the review worktree, later `tsc -b`), not file mtimes alone. Polling comments + status + PR state every ~30 s for ~20 min ended on its own in a STEP 1.5-A terminal state (`needs input`), so no comment and no status change were needed. Posting a [WATCHDOG] comment would have been noise on top of an already-clear one.
4. **The loop counter counts history, not the current round.** Three dispatches = implementer + two review attempts across a task that also had an earlier stand-down (4682 owned the same design). None of them was a rejected fix.

# Process notes

- `gh` default token is <ambient-account>; for <github-org>/taskmanager use `printf "protocol=https\nhost=github.com\npath=<github-org>/taskmanager.git\n\n" | git credential fill` and export the password as `GH_TOKEN` (the pattern already in memory).
- A reused scratch dir name (`C:\temp\wd4680`) can already hold another session's files - check `ls` before trusting a fixed filename.
- API hiccup: right after the squash-merge the TaskManager API returned an empty body twice for ~30 s (develop merge likely triggered a restart); retry after 20 s instead of treating it as data.
- The local `taskmanager-4680` worktree held two unpushed develop merges (19:50, 20:21) that nobody pushed; the reviewer worked in separate worktrees. Leave such worktrees alone until the live session ends.

# Connections

[[watchdog-confidence-monitor-review-to-todo-bounce-while-remaining-work-is-human-gated-4490]], [[taskmanager-confidence-monitor-bounces-human-gated-task-testing-to-todo-5121]], [[taskmanager-confidence-hold-fires-late-write-time-covers-only-prioritize-refine-lanes-sweep-starts-at-todo-5531]], [[watchdog-live-concurrent-session-detection-before-worktree-edit]], [[taskmanager-4680-quote-validity-completion-pr411-adopted-unpushed-branch-start-process-semicolon-drops-trx-logger]].

# Actionable Takeaways

- Watchdog on a `review` task with an open PR: before anything else list processes touching the task's worktrees/scratch dirs; if a review is running, poll (comments, status, PR state) and stand down when it reaches `needs input` / `testing`.
- A `needs input` comment of the form "Accept implementation confidence N" is a finished hand-off, not a stuck loop - exit silently.
- If the reviewer dies before posting, the quick win is STEP 2.E (merged PR, stale status) - not applicable here because the reviewer completed its own ClickUp step.
