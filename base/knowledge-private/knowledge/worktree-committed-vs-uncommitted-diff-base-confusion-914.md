---
title: git diff origin/develop...HEAD hides uncommitted WIP — use git diff HEAD to see the real worktree state
source: JengoWork task 914 (WebAuthn/passkey enforcement on JIT-approvals), passwordmanager + taskmanager repos
type: pattern
date_integrated: 2026-08-29
tags: [worktree-investigation, git-diff, abandoned-wip, stale-scope-check]
relevance_to_jengo: corrects a real undercounting bug in how Jengo assesses "how much of this task is already done" when a matching worktree is found — directly extends the existing STALE-SCOPE-VS-REWRITTEN-DESCRIPTION / abandoned-worktree-reuse checks in the TODO-task prompt
---

# git diff origin/develop...HEAD hides uncommitted WIP

## Core Claim

When a task dispatch finds a pre-existing worktree (per the "STRUCTURAL CROSS-CHECK" step in
the TODO-task prompt), the natural first move is `git diff origin/develop...HEAD -- <file>` to
see "what has this branch already added". That command **only shows committed history** — it
silently omits any uncommitted working-tree changes, even large, complete, well-tested ones.

On task 914, this led to a real ~15-minute misdiagnosis: `git diff origin/develop...HEAD` on
the vault repo's `AccessApprovalsController.cs`/`Program.cs`/`ApplicationDbContext.cs` showed
only a thin sliver of scaffolding (a controller skeleton with no WebAuthn enforcement wired in
at all), because the branch's only real commit was a one-line `wip(914): plan ...` bootstrap
commit. The actual implementation — DI registration, Fido2 config, SQLite migration blocks, the
full decide-endpoint gate logic (secret-link degrade, ApiKey-principal rejection, assertion
requirement) — was sitting **uncommitted** in the working tree the whole time, fully written and
internally consistent. `git status --short` had already listed these files as `M`/`??`, but the
diff-inspection step used the wrong diff base and concluded "mostly unimplemented, needs full
build-out" when the real state was "essentially complete, needs verification + a few genuine
gaps filled in."

## The fix

Once a worktree is confirmed to exist and `git status --short` shows modified/untracked files,
use **`git diff HEAD -- <path>`** (working tree vs. the branch's own last commit), not
`git diff origin/develop...HEAD` (branch tip vs. base tip), to see what a prior session actually
wrote. The two answer different questions:

- `git diff origin/develop...HEAD` → "what did this branch commit, relative to base" — correct
  for reviewing finished, pushed work, or estimating a PR's eventual diff size.
- `git diff HEAD` (or `git status --short` + reading files directly) → "what's sitting in this
  checkout right now, committed or not" — the correct question when investigating a worktree
  you're about to continue work in.

A worktree whose only commit is a one-line WIP/bootstrap placeholder (a common pattern from the
"open a draft PR immediately" protocol — the bootstrap commit exists only so GitHub has
something to open a PR against) will make `git diff origin/develop...HEAD` look almost empty
even when the working tree holds a large, real, uncommitted implementation.

## Implications for Jengo

Add this as an explicit sub-step to the existing "ABANDONED-WIP-NO-PR VARIANT" (4b) and
"LIVE-VS-STALE CHECK" logic already in the TODO-task prompt: those steps already say to run
`git status`/`git diff HEAD --stat`, but a session can still reach for the more familiar
`git diff origin/<base>...HEAD` out of habit when trying to understand what a branch already
contains, especially when skimming multiple files in sequence. The lesson generalizes: **any
time the investigation goal is "what has this worktree already done" (as opposed to "what will
this PR's diff look like once committed and pushed"), the diff base must include the working
tree, not just committed history on the branch tip.**

## Connections to Existing Knowledge

- [[worktree-pending-diff-prior-session]] (abandoned-WIP detection) — this note is the specific
  git-command-level mechanism behind why that check can under-detect: even a session that
  correctly runs `git status --short` and sees real changes can still misjudge *how much* is
  done if the follow-up per-file inspection reaches for the wrong diff base.
- [[live-concurrent-worktree-detection-via-repeated-diff-growth]] — same worktree-investigation
  family; that note is about detecting a worktree that's *actively* growing, this one is about
  correctly reading a worktree that's *already* large but static.
