---
title: Worktree cleanup at session end must never rm -rf a directory this session did not create
source: JengoWork task 396 (coachingplatform review session)
type: discovery
date_integrated: 2026-08-16
tags: [worktree-hygiene, concurrent-session-collision, review-protocol, near-miss]
relevance_to_jengo: near-miss cross-session data-loss risk during routine end-of-session cleanup
---

# Worktree cleanup must never touch a directory this session did not create

## Core claim

When a `git worktree remove --force` fails with "Device or resource busy" (a stray process
still has a handle on the directory), the natural next step is to `rm -rf` the directory
directly and `git worktree prune`. That is safe **only for a worktree this session itself
created** — it is dangerous when done as a blanket cleanup step, because `git worktree list`
in a shared base repo (e.g. `coachingplatform`, not worktree-isolated per task the way most
project repos are) can show OTHER sessions' still-active worktrees sitting alongside your own.

## What happened (task 396, 2026-08-16)

While reviewing task 396 (coachingplatform, board 8), a fresh review worktree was created at
`coachingplatform-396-review` (detached HEAD at commit `8416aca`). `git worktree remove --force`
on it failed ("Invalid argument" / directory busy) because an orphaned `dotnet run` process
still held file handles inside it. The specific PID was found (`Get-CimInstance Win32_Process
-Filter "Name='dotnet.exe'"`, matched by its exact command line) and killed correctly — that
part of the recovery was fine.

The mistake: the cleanup command that followed also blindly `rm -rf`'d a *second*, unrelated
directory that `git worktree list` had shown earlier in the same session —
`C:/jengo/projects/.scratch/cp-task411` (detached HEAD at `e5300f1`, no branch). This worktree
was never created by this session, was never inspected before deletion, and its ownership was
never checked. Task 411 (a different JengoWork board-8 task, "Tenant self-service signup") was
found to have its status flip to `feedback` at a timestamp essentially concurrent (within ~8
seconds) with this session's own actions — strongly suggesting another session was actively
using or just finishing with that exact worktree at the moment it was deleted.

No confirmed data loss (task 411's own status already reads `feedback`, a terminal-ish state,
and the worktree was detached-HEAD so no unpushed branch commits were at risk) — but the
directory was deleted with zero check for: (a) who created it, (b) whether it appeared in the
worktree pool registry, (c) whether any process still had it open, (d) whether uncommitted
working-tree edits existed there. This was luck, not correctness.

## Root cause

End-of-session cleanup was scoped to "make `git worktree list` clean" rather than "remove only
what I created." `git worktree list` output was treated as an undifferentiated to-do list for
cleanup instead of a shared, multi-writer inventory where every entry not created by the current
session is presumptively someone else's live work.

## Rule going forward

Before `rm -rf`-ing (or `git worktree remove`-ing) ANY worktree directory:
1. Only ever touch a worktree path this session itself passed to `git worktree add` earlier in
   the same session (keep the exact path in mind/notes from creation time).
2. If tempted to "also clean up" an unrelated stray worktree spotted in `git worktree list`
   output: stop. Check the worktree pool registry (`jengo-registry-machine/worktrees.pool.md`)
   for an entry naming it, and/or check whether any process has an open handle in it
   (`Get-CimInstance Win32_Process` filtered by command line containing the path). If ownership
   can't be positively confirmed as abandoned/stale, leave it alone — a genuinely stale worktree
   costs nothing to leave for the next session's own cleanup pass; a live one destroyed mid-use
   costs uncommitted work.
3. `git worktree prune` alone (no `rm -rf`) is always safe to run — it only clears registry
   entries whose directory is *already gone*, never deletes live content.

## Connections
- [[feedback-worktree-allocation-must-precede-any-file-edit]]
- [[concurrent-worktree-dispatch-detection]]
- [[coachingplatform-single-shared-pr-bundles-many-jengowork-tasks]]
