---
name: git-commit-no-pathspec-sweeps-concurrent-session-staged-files-4550
description: A correctly-scoped `git add <exact files>` in a shared, non-worktree-isolated repo is not enough - a bare `git commit` afterward still commits the whole index, sweeping in whatever a concurrent session already staged
metadata:
  type: project
---

## What happened

During task 4550's mandatory jengo-integration wrap-up, I staged exactly 5
files in `jengo-knowledge-private` with `git add <path1> <path2> ...`
(never `git add -A` - the existing hard rule was followed correctly).
`git status --short` right after the `add` showed exactly those 5 files as
staged, with everything else still untracked/unstaged.

The subsequent `git commit -m "..."` (no pathspec) committed 8 files, not
5. `git show --stat HEAD` after the push revealed the extra 3:
`episodic/2026-09-29-4361-sequence.md`, a knowledge doc for task 4361
(`taskmanager-4361-canonical-service-claim-grep-all-mutation-sites.md`),
and `logs/session-counter.txt` - none of which I touched, all of which
belonged to a concurrent session working task 4361.

## Root cause

`git commit` with no pathspec commits the ENTIRE index at the moment it
runs, not just the paths a specific `git add` call happened to touch. In a
shared, non-worktree-isolated repo (this org's `jengo-system-private` /
`jengo-knowledge-private` convention - both are direct-commit, not
per-session worktrees), a concurrent session can stage its own files into
that same shared `.git/index` between my `git add` and my `git commit`.
`git add <specific files>` only guarantees what I *added*; it says nothing
about what was *already staged* by someone else at commit time.

## Why this one was benign

Checked `git show HEAD -- <swept path>` for both new files and the content
was complete, well-formed, and legitimate task-4361 work - not a
half-written truncation snapshot. `git log --oneline --all` confirmed no
other commit contains these paths, so nothing was duplicated or lost either
- the other session's work simply landed under my commit's message/SHA
instead of its own. Purely an attribution blemish, not data loss. Did not
force-push or rewrite history to "fix" this, since a rewrite on a shared
repo with concurrent pushes could cause the exact harm this note is about
avoiding.

## The fix

Two options, use at least one every time:
1. **Pathspec-scope the commit itself**: `git commit -- <exact files> -m "..."`
   commits only those paths from the index and leaves any other staged
   changes still staged (harmless - the other session's own commit will
   pick them up, or leave them staged for later).
2. **Verify before committing**: `git diff --cached --name-only`
   immediately before the commit call, and confirm the list matches
   exactly what you intended. If it doesn't, `git restore --staged
   <extra paths>` before committing.

Formalized as Rule 32 in `jengo-system-private/rules/zero-tolerance.md`,
in the same "shared-non-worktree-isolated-repo" family as Rule 31 (the
reflection-log truncation race) - a different mechanism (index-scoping vs.
working-copy truncation) with the same root context: multiple concurrent
sessions committing directly to the same shared clone.

## Reuse

Apply the pathspec-scoped commit (option 1) as the default going forward
for ANY commit in `jengo-system-private` or `jengo-knowledge-private`, not
just when a problem is already suspected - the whole point is this failure
mode produces a clean push with no error, so it's silent unless you
specifically check the pushed commit's file list afterward.
