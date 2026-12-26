---
title: Consolidating N independent mutation targets into 1 shared resource needs a lock spanning the WHOLE lifecycle, not just the git-sync slice
source: a client Insights task 869eg0pck / PR #885 (deploy-test.py worktree isolation)
type: pattern
date_integrated: 2026-08-10
tags: [code-review, concurrency, locking, git-worktree, deploy-pipeline, a client-platform]
relevance_to_jengo: Adds a new review check (thirty-fifth-ish branch) to the class of "diff looks complete, but a new state/resource it introduces has a latent collision surface the diff's own new lock code claims to close but doesn't fully cover" — same family as the STATE-ENABLING CHECK and FAIL-OPEN-DEFAULT checks already in the review protocol, but the trigger condition is distinct enough to name separately: a *consolidation* (N formerly-independent things become 1 shared thing) rather than a *new reachable state*.
---

# Shared-Resource Consolidation Lock Scope Must Cover the Whole Lifecycle, Not Just the First Phase

## Core Claims

1. When a PR *consolidates* N previously-independent mutation targets (e.g. N separate git
   checkouts, one per launch folder) into 1 shared mutation target (one dedicated worktree),
   it creates a NEW collision surface between the N former callers that did not exist before —
   even if the PR's stated goal was only to protect that shared target from a THIRD party (an
   agent reading files in one of the N folders), not from the N callers colliding with each other.
2. A lock added to guard the new shared resource is only as good as its scope. If the lock is
   acquired/released inside a narrow helper function that only covers the FIRST phase of the
   resource's use (e.g. git checkout/sync) but a LATER phase (e.g. build output written into the
   same resource) happens in a different function, outside that lock, the lock's own docstring
   claim ("keeps concurrent runs from mutating it at the same time") is false for the unprotected
   phase.
3. This is invisible to a diff-only read that stops at "is there a lock, does it look
   correctly implemented" — the lock code itself can be textbook-correct (proper O_CREAT|O_EXCL
   advisory lock, stale-lock breaking, wait-with-timeout) while still not covering the full
   window it claims to.
4. Detect by: for every new shared resource a PR introduces, list EVERY phase that
   reads/writes it (not just the phase the lock's docstring calls out), and check whether the
   lock's acquire/release calls actually bracket ALL of them — trace call sites across function
   boundaries, don't assume a lock acquired inside a sub-function protects code the caller runs
   after that sub-function returns.

## Key Concepts

- **Consolidation trap**: refactoring N independent things into 1 shared thing always creates an
  N-vs-N (or N-vs-itself) collision surface that didn't exist when each of the N things was
  independent — even when the refactor's stated motivation was an unrelated M-vs-1 collision
  (agent vs. shared folder, in this case).
- **Lock scope vs. resource lifecycle**: a lock's protection is only as wide as its own
  acquire/release call sites, not as wide as "the resource it's named after." A resource can have
  multiple phases of use (sync phase, build phase, deploy phase) with the lock covering only one.

## Architecture / Mechanism

Concretely, in `deploy-test.py` (a client Insights):
- Before this PR: each launch folder (`C:\buildagents\a client-platform`,
  `C:\projects\a client-platform`) had its own independent git checkout as `REPO_ROOT`. Two
  concurrent `deploy-test.py` runs from different folders were automatically safe from each
  other — separate working trees, nothing shared.
- The PR consolidates ALL git/build work into one shared worktree
  (`C:\deploy-worktrees\a client-platform-test`) regardless of which folder launched the script.
  This is the whole point — it's what makes the script safe from a THIRD-party agent reading
  files in the launch folder.
- But it also means two concurrent deploy-test.py runs (started from different clones, or even
  the same one) now target the SAME shared worktree — a collision surface that used to be
  structurally impossible.
- The PR does add `_acquire_worktree_lock()`/`_release_worktree_lock()`, with a docstring
  explicitly naming this exact risk: "Two deploy-test.py runs launched from different clones at
  the same moment used to be automatically safe from each other... Now that git/build work is
  consolidated into one shared worktree, this keeps concurrent runs from mutating it at the same
  time."
- However the lock is acquired/released entirely INSIDE `ensure_worktree()` — specifically
  around only the git fetch/checkout/reset/clean steps. It is released (`finally:
  _release_worktree_lock()`) before `ensure_worktree()` even returns, i.e. before
  `_configure_repo_paths()` rebinds `REPO_ROOT` to the worktree, and long before `main()`'s
  later, separate call to `build_backend()`/`build_frontend()` — which write `dotnet publish`
  and `npm run build` output into that SAME worktree directory.
- Reachable failure: process A resets the worktree to commit X, releases the lock, starts
  building; process B (a second concurrent manual deploy) acquires the now-free lock, resets the
  SAME worktree to commit Y and `git clean -fd`s it WHILE A's build is still reading files from
  it — silently mixing two commits into one build. This is exactly the "git operations collide
  and can silently produce inconsistent... results" failure class the parent ticket
  (`869eg0pck`) was filed to eliminate — just moved from "agent vs. deploy script" to "deploy vs.
  itself."

## Implications for Jengo

- When reviewing any PR that **consolidates** N previously-independent state/resources into 1
  shared one (a shared worktree, a shared temp directory, a shared cache, a shared lock file, a
  shared connection pool) — even when the PR's stated motivation is protecting that resource from
  an unrelated third party — explicitly ask "what NEW collision exists between the N former
  independent users of this resource, now that they share it?" and verify any added lock/mutex
  covers the resource's ENTIRE lifecycle of use, not just the phase the PR's author was thinking
  about when they added it.
- Trace lock acquire/release call sites across function boundaries. A lock acquired and released
  entirely inside a helper function does NOT protect code the caller runs after that helper
  returns, even if that later code touches the exact same resource the helper's lock was guarding.

## Connections to Existing Knowledge

- Same family as `STATE-ENABLING CHECK` (a PR makes a previously-impossible state reachable,
  and some untouched consumer never accounted for it) and
  `FAIL-OPEN-DEFAULT-ON-EXISTING-RECORDS CHECK` in the review protocol embedded in
  `jengo-agi`'s `BuildReviewTaskPrompt` — but the trigger here is specifically "N things
  consolidated into 1 shared thing," not "a new boolean/state becomes reachable."
- Related to `ROLLBACK-ASYMMETRIC-EXCLUSION-LIST CHECK` (a filter/guard defined once but not
  applied identically to every code path that touches the guarded resource) — same shape
  (guard exists, but its actual coverage is narrower than its own stated purpose), different
  domain (locking vs. filtering).

## Actionable Takeaways

- Added as a candidate new numbered check for the review protocol prompt (not yet added to
  `AgentCoordinator.cs` — this is a single confirmed occurrence; add it to the embedded review
  checklist if this pattern recurs on a second task).
- On task 869eg0pck / PR #885: flagged CHANGES REQUESTED, task moved back to `todo` with exact
  file:line references (`deploy-test.py:421,473` for the lock's actual scope,
  `deploy-test.py:~1473-1479` for the unprotected build phase) and a concrete fix (hold the lock
  across the whole worktree-dependent window, not just the sync step).
