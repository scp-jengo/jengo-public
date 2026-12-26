---
title: A scoped `git add <files>` does not make `git commit -m` safe in a shared repo — it commits the whole index
source: Task 1959 refinement session (jengo-knowledge-private)
type: pattern
date_integrated: 2026-09-07
tags: [git, shared-repo, concurrent-sessions, hard-rule-gap]
relevance_to_jengo: jengo-knowledge-private (and every other shared, non-worktree-isolated repo: identity-private, system-private, world-private, registry-machine) is edited concurrently by multiple sessions. The existing "never git add -A" guidance is necessary but not sufficient.
---

# `git commit -m "..."` with no pathspec commits the ENTIRE index, not just what you just staged

## Core claim

Zero-tolerance/system guidance repeatedly warns "never `git add -A`, stage only the exact
files you changed" to avoid sweeping in a concurrent session's uncommitted work in a shared
repo. That's necessary but not sufficient: if ANOTHER session already ran `git add` on ITS
OWN file(s) before you ran your own scoped `git add <your files>`, those files are already
sitting in the shared index — and a plain `git commit -m "..."` (no pathspec) commits
**everything currently staged**, not just the paths you named in your `git add`.

Confirmed live on task 1959 (2026-09-07): ran `git add events/session.jsonl
insights/insights.jsonl knowledge/<my-file>.md logs/reflection.log.md` — a correctly scoped,
explicit 4-file `git add`, exactly per the hard rule. `git status --short` right after showed
only those 4 files as `M ` (staged). But a concurrent session had, moments earlier, already
`git add`ed its own new file (`knowledge/automated-scanner-jengowork-task-filing-4-rules-2585.md`)
without committing it yet. The subsequent `git commit -m "..."` (no `--` pathspec) committed
all 5 files — my 4 plus the other session's 1 — into a single commit authored under my
session's message, even though `git status` immediately before commit only showed my 4 files
listed as freshly staged by ME (it doesn't distinguish "staged by me this instant" from
"already staged by someone else").

## Why `git status` didn't catch it

`git status --short` shows the current state of the index vs. HEAD vs. working tree — it does
NOT show *when* or *by which process* something was staged. Running `git add` on your own
files and then `git status` only confirms your files ARE staged; it says nothing about whether
OTHER files are also staged from a source outside your own command.

## The fix

Before running `git commit -m "..."` in any shared (non-worktree-isolated) repo, run
`git diff --cached --name-only` immediately beforehand and confirm the list contains ONLY
the file(s) your own `git add` just named. If it contains anything else, do NOT commit with a
bare `-m` — either:
- `git commit -m "..." -- <exact files>` (explicit pathspec limits the commit to those paths
  even if other files are staged), or
- `git reset HEAD <the-other-session's-file>` first (unstage it, leaving it exactly as it was —
  still uncommitted in that session's own working copy, untouched otherwise) then commit
  normally.

Prefer the pathspec form (`commit -m "..." -- <files>`) as the default habit — it's a single
extra token and makes the scoping mistake structurally impossible, rather than relying on a
manual diff-check step that can itself be skipped under time pressure.

## Outcome this time

The commingled file was benign (a legitimate, well-formed knowledge doc from a different
session, no secrets, no broken content) — content-wise nothing was lost or corrupted, it just
ended up authored under the wrong session's commit message. Low-harm this time; the fix above
is what prevents a future instance where the other session's staged file is either
sensitive/incomplete or where the mixed authorship actually matters (e.g. mid-flight content
that session wasn't ready to commit yet).

## Cross-reference

Complements the existing "never `git add -A`" guidance in `CLAUDE.md` Hard Rules and Step B/C/E
of the mandatory session-wrap-up (jengo-integration.md) — those cover the staging side; this
covers the commit side, which the existing wording doesn't.
