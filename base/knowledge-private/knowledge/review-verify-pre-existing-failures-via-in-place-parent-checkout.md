---
title: Verify a PR's "pre-existing failure" claim by detaching to the parent commit in-place, in the task's own worktree
source: task 869ecwbcq review session, 2026-08-03, PR #809 (a client-platform)
type: pattern
date_integrated: 2026-08-03
tags: [code-review, verification-gate, git, a client-platform, testing]
relevance_to_jengo: A cheap, no-extra-clone technique for the review protocol's mandatory independent-verification step whenever a PR claims some failing tests are "pre-existing and unrelated."
---

# Verify pre-existing-failure claims via in-place parent-commit checkout

## Core Claims

1. When a PR's own description/comment claims N test failures are "pre-existing, confirmed via
   git stash on unmodified develop," that claim is exactly the kind of thing the review
   protocol's VERIFICATION GATE requires independently re-proving, not inheriting.
2. The cheapest way to reprove it does NOT require a second clone or worktree: inside the task's
   own existing worktree (already checked out on the PR branch, working tree already clean),
   `git checkout HEAD~1 --detach` moves to the commit immediately before the PR's fix commit,
   run only the named failing tests there, then `git checkout <original-branch>` restores the
   worktree exactly as it was (verified via `git status` showing clean + "up to date with
   origin/<branch>" both before and after).
3. This works cleanly when the PR is a single commit (or the reviewer only needs the direct
   parent, not the full base-branch history) — `HEAD~1` is a precise, disposable detach, not a
   destructive operation, as long as the worktree has no uncommitted changes before starting
   (confirmed via `git status` first, per the standing worktree-hygiene rule).
4. Applied on task 869ecwbcq / PR #809: the PR claimed 5 `a client.Services.Core.Tests` failures
   were pre-existing timezone/date-assertion flakes. Running those 5 by name at `HEAD~1`
   reproduced byte-identical failures (same expected/actual values, same stack lines) — proving
   the claim without needing to fetch/build a separate develop checkout.
5. Separately, this same session's `a client.Services.Integration.Tests` 16 failures (WordPress
   completeness-grade gate) turned out to already be a fully-documented, known pre-existing gap
   — see [[a client-platform-integration-tests-blind-spot-wordpress-completeness-gate]] — so no
   new verification was needed there, just recognition that the failure signature matched.

## Key Concepts

- **In-place detach-and-restore**: cheaper than a disposable worktree/clone when the reviewer
  already has a clean checkout of the PR branch open — no `git worktree add`, no re-fetch, no
  re-build-from-scratch dependency restore (usually incremental).
- Distinct from the DIFF3/STOWAWAY-style merge-conflict checks elsewhere in the review
  protocol — this is for verifying a *test-failure* claim, not a merge conflict.

## Implications for Jengo

- Add this as the default first move (before reaching for a second clone) whenever a PR body
  says "N failures, pre-existing, confirmed via X" and the reviewer's own worktree for that task
  already exists and is clean. Only fall back to a separate clone/worktree if the PR spans many
  commits and `HEAD~1` wouldn't isolate the claim cleanly.

## Connections to Existing Knowledge

- [[a client-platform-integration-tests-blind-spot-wordpress-completeness-gate]] — the other,
  already-known pre-existing-failure class hit in the same session (no re-verification needed,
  just pattern recognition).
- [[git-reset-hard-in-worktree-destroys-own-uncommitted-edits]] — the adjacent caution: only
  safe because `git status` was checked clean before detaching, and no destructive reset was
  used to get back (`git checkout <branch>` is non-destructive when the tree is already clean).

## Actionable Takeaways

- When reviewing a a client-platform (or any) PR that claims specific pre-existing failures,
  detach to `HEAD~1` in-place, filter-run just the named tests, compare error text verbatim,
  then switch back to the branch — cheaper than any parallel-clone approach and leaves no
  residue.
