---
name: shared-repo-scoped-git-add-still-picks-up-concurrent-staged-file
description: Even a correctly-scoped `git add <specific files>` in a shared, non-worktree-isolated repo can still commit an unrelated concurrent session's file, because `git commit` (no pathspec) commits the whole index, not just what this call staged.
metadata:
  type: feedback
---

Confirmed 2026-09-19, task 3678 (jengo-live-meeting refinement), in
`jengo-knowledge-private` (a shared repo per Step B/C/E/F/G of the orchestration
prompt, not worktree-isolated). Followed the standing rule to never `git add -A`
in a shared repo and instead ran `git add logs/reflection.log.md
logs/session-counter.txt events/session.jsonl` — three exact paths. The resulting
commit still included a fourth, unrelated file
(`knowledge/jengo-live-meeting-highlights-already-shipped-verify-via-live-data-3716.md`)
that this session never touched or referenced.

Root cause: `git commit` with no pathspec commits the *entire current index*, not
just the paths named in the immediately-preceding `git add`. If a concurrent
session had already run its own `git add` on a different file in this same shared
working directory before this session's `git commit` ran, that file was sitting in
the index and rode along — scoping the `add` call does not protect against work
another session already staged.

**Why:** the existing "never `git add -A`" guidance (Step B/C/E/F/G in the
orchestration prompt, and prior memory
`jengo-identity-repos-shared-across-concurrent-sessions.md`) assumes the risk is
*this* session sweeping up an untracked file with a broad add. It does not cover
the narrower race where the *other* session's own `git add` already happened by
the time this session commits — a scoped add is not sufficient protection there.

**How to apply:** in these shared, non-worktree repos, prefer `git commit -- <exact
paths>` (pathspec on the commit itself) over `git add <paths> && git commit` with
no pathspec — a pathspec on `commit` restricts the snapshot to exactly those paths
regardless of what else is sitting in the index, sidestepping the race entirely.
When a commit has already landed with an unexpected extra file: check whether the
extra content is legitimate work from another session (usually is, per this
occurrence) before deciding whether to revert — reverting/splitting after an
already-pushed shared-repo commit risks colliding with that other session's still-
in-progress work more than the misattributed commit message ever would.
