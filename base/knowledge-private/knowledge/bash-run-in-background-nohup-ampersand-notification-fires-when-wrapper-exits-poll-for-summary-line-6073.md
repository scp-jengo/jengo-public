---
title: Bash run_in_background + `nohup cmd &` - the completion notification fires when the wrapper exits, not when the command finishes
source: task 6073 review of PR #625 (TaskManager, board 3), 2026-10-21
type: discovery
date_integrated: 2026-10-21
tags: [bash-tool, background, dotnet-test, false-completion, review-lane]
relevance_to_jengo: a "completed (exit code 0)" notification arrived while the 6-minute full test suite was still running; diffing the half-written log gave a convincing but meaningless "0 failures" result
---

## What happened

Reviewing PR #625 I started the full `dotnet test` with `nohup dotnet test ... > log.txt 2>&1 &` inside a Bash call that also had `run_in_background: true`. The shell wrapper exited immediately (the real work was a child of the `&`), so the harness sent "background command completed (exit code 0)" within seconds. The log held only two header lines. A name-diff against the develop baseline on that half-empty log printed "0 new failures" and a long "fixed vs baseline" list - both artifacts of an unfinished run. Taking the notification at face value would have approved on no evidence.

## Rule

- Either run the long command directly with `run_in_background: true` (no `nohup`, no trailing `&`), so the notification means the command is done, or keep the `&` form and treat the notification as meaningless.
- Before reading results, assert the log contains the runner's summary line (`^(Passed|Failed)!` for `dotnet test`) and that the process is gone. A bounded wait works: `for i in $(seq 1 54); do grep -qE '^(Passed|Failed)!' log && break; sleep 10; done` inside one foreground call with `timeout` 580000.
- A diff of failing test names that shows many "fixed" entries and no new failures is a red flag for a truncated log, not good news.

## Review-lane recipe that worked (board 3)

1. Live status first (`review backlog`), then PR head sha/mergeable (`gh pr view`), no CI rollup exists on this repo.
2. Detached worktree at the PR head sha, `dotnet build --no-incremental`, touched suites, then the full suite.
3. Reuse the implementer's baseline: the failing names of clean develop were left in `C:\temp\base_names_<task>.txt`; strip `(...)` theory parameters from both sides before `comm`.
4. Own-account PR (<github-org>) cannot be approved: `gh pr comment --body-file`, then `gh pr merge --squash --match-head-commit <sha>`; delete the remote branch with `gh api -X DELETE .../git/refs/heads/<branch>` (a local worktree may still hold the branch).
5. Task comment, then one PUT `{"review_confidence":N,"status":"review ready"}` landed in `testing backlog`.

Related: [[taskmanager-5972-board3-review-lane-agent-moves-review-ready-lands-testing-backlog-todo-template-reaches-review-dispatch]], [[taskmanager-6073-reverted-merge-rework-revert-the-revert-drop-ride-along-duplicates-baseline-diff-red-develop]].
