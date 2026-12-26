---
name: review-pr-stacked-on-open-actively-modified-sibling-base-968
description: >-
  Reviewing a PR whose base is a still-open (not merged, not auto-closed)
  sibling task's feature branch: gh pr view's mergeable/mergeStateStatus can
  flip between calls because a concurrent session is actively pushing to
  that base branch right now. Confirm via `git worktree list`, review the
  diff on its own merits, don't merge, set blocked, document the dependency.
---

## Context

Task 968 (coachingplatform, Coach OS - generic embed.js widget) had its PR #27
opened stacked on PR #26 (`feat/1003-beheerder-chat`, covering sibling tasks
1003/1004/1005) rather than on `develop` - an intentional stack, not a mistake
(the implementer's own comment said "gestapeld op #26").

## What happened

`gh pr view 26 --json mergeable,mergeStateStatus` returned `CONFLICTING`/`DIRTY`
on the first call, then `MERGEABLE`/`CLEAN` a few seconds later, then
`CONFLICTING`/`DIRTY` again on a third call - with a *different* `headRefOid`
each time it changed. This is not GitHub's well-known lazy-mergeability-cache
quirk (null/UNKNOWN converging to a stable value) - the head commit was
genuinely moving. `git worktree list` in the base repo confirmed a live
worktree (`coachingplatform-1004-beheerder-chat`) checked out on exactly that
branch - a different, concurrently-running session (working task 1004, a
sibling of 1003/1005) was actively pushing new commits to the shared branch
while this review was in progress.

This is a distinct failure mode from the two already-documented stacked-PR
patterns:
- `stacked-pr-base-deleted-auto-close-recovery.md` - base branch was deleted
  after a squash-merge, PR auto-closed.
- `stacked-pr-on-merged-predecessor-stale-diff-plus-concurrent-merge-gap-657.md`
  - predecessor already squash-merged, `gh pr diff` shows a stale cumulative
  diff.

Here the predecessor is **still open, still unmerged, and being actively
worked on by another session concurrently** - `gh pr view`'s mergeability
fields are a live, unstable signal, not evidence of anything wrong with
either PR.

## What to do

1. The dependent PR's *own* diff (against its actual base, not against
   `develop`) is reviewable independently of the base's churn - review and
   verify it normally (`headRefOid` for the dependent PR itself was stable
   throughout in this case, since the concurrent session was only touching
   the base branch).
2. Do not attempt to merge the dependent PR while the base is moving -
   confirm via `git worktree list` on the base repo (fast, no GitHub API
   round-trip, no risk of colliding with the other session) rather than
   polling `gh pr view` repeatedly.
3. Do not touch the base branch/PR yourself even though the fix (resolving
   whatever transient conflict exists) might look trivial - it belongs to a
   different task with its own active session; touching it risks a real
   collision (confirmed in the stacked-PR "Variant" precedent).
4. Post the review verdict on the dependent task's own comment thread with
   the verification evidence, set status to `blocked` (not `review` - that
   just re-queues an already-complete review), and record the dependency in
   `pr-dependencies.md` so the next session that picks up either task doesn't
   have to re-derive this.
5. Once the base PR merges into the real integration branch, the dependent
   PR's review does not need to be redone - only re-verify it is still clean
   against the new base before merging straight through.

## Principle

A PR's own `mergeable`/`mergeStateStatus` fields describe its relationship to
its *current* base ref, which for a stacked PR is not a fixed target - if
that base is itself an open, unmerged branch, its churn is real signal (not
API flakiness) that a live, concurrent edit is happening. `git worktree list`
on the base repo is a cheap, repo-local way to confirm this without extra
GitHub API calls, and is more reliable than inferring collision purely from
`gh pr view` output changing between calls.
