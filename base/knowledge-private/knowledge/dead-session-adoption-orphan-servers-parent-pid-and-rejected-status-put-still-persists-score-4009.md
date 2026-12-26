---
title: Adopting a dead session's worktree - orphan dev servers (parent PID gone) and a rejected status PUT that still stores the score
source: JengoWork task 4009 (JengoKnowledge), TODO dispatch 2026-10-13 after an unstick-sweep
type: pattern
date_integrated: 2026-10-13
tags: [orchestration, worktree, liveness, orphan-process, dll-lock, jengowork, score-gate, lane-transition]
relevance_to_jengo: Every re-dispatch after an unstick-sweep lands on a worktree a previous session may have left in any state; this makes the live-vs-dead call in one command and avoids a locked build.
---

# Adopting a dead session's worktree

## Situation (task 4009)

An unstick-sweep reset a task that had sat in `busy`, and the new TODO dispatch found: a task-named worktree with 5 real implementation commits, pushed, a draft PR with a "Started" comment, a clean tree - and a vite dev server plus an API server (and their scratch dir) still running from the earlier session. Last commit 14 minutes old, so "is it still live?" was a real question.

## Liveness in one command (stronger than re-diffing the worktree)

The prompt's live-vs-stale check (repeat `git status` until stable for minutes) is slow and can be fooled. A direct signal:

1. Find processes that belong to the old session: `Get-CimInstance Win32_Process | Where-Object CommandLine -match '<taskId>|<worktree path>'` (the launcher scripts are often `bash.exe /c/temp/<scratch>/run_*.sh`), then their children by `ParentProcessId`.
2. For each launcher, look up ITS parent (`Get-CimInstance Win32_Process -Filter "ProcessId=<ppid>"`). **Parent gone = the session that started it is dead** and the servers are orphans. Parent alive = a concurrent session, hands off.
3. Cross-check with file mtimes in the scratch dir (the last write was ~5 minutes before the dispatch) and `date_updated` on the task.

## Why it matters: orphan servers lock the build

The orphaned API was running `bin/Debug/.../JengoKnowledge.API.dll` out of the worktree, so a `dotnet build --no-incremental` would have failed on locked DLLs (and port-squatted the ports the e2e scripts default to). Kill ONLY those PIDs (`Stop-Process -Id ...`; resolve the real listening PID with `Get-NetTCPConnection -LocalPort`, because a bash `$$`/`$!` is an MSYS pid that `taskkill` does not understand - `taskkill //F //PID $(cat x.pid)` silently did nothing for the vite server). Then run your own throwaway instance on different ports and stop it the same way.

## Adopting the work is not trusting it

Rebuild (`--no-incremental`), re-run the whole test suite and the e2e scripts on your own instance, look at the screenshots, read the core service. A previous session's "verified" claim and its logs are not evidence for the review/test gate. Then finish what it left open (here: docs, PR body, progress entry), mark the PR ready, report.

## Rejected status PUT still stores the score

On board 75 `PUT {"implementation_confidence":78,"status":"review"}` from `todo` answered `403 transition from 'todo' to 'review' is not in the allowed transitions configured for this lane`, but a follow-up GET showed `implementation_confidence: 78` stored: the score field is applied before the transition is validated. The repair is the lane path already documented in `jengo-system-private/CLAUDE.md`: PUT `busy`, POST a comment (must come AFTER the move to busy, else `422 gate: comment`), PUT `review`. Start the TODO session by moving to `busy` so the final move is one PUT. Reading the response body for `err`/`gate` is still the only reliable success check.

## Connections

- [[jengoknowledge-git-parity-versioning-4009-pr64-one-version-store-drafts-in-own-tables-git-replay-cutover]] (the work that was adopted)
- Prior art for the same lane path: task 4029 note `taskmanager-4029-sprint-entity-already-on-develop-todo-review-needs-busy-plus-comment`.
- `knowledge/live-concurrent-worktree-detection-via-repeated-diff-growth.md` (the slower diff-growth check this complements).
