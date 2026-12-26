---
title: Cherry-pick a sibling's unmerged commit onto a fresh develop-based branch (not stack on it) when both tasks share a base
source: JengoWork task 483 (Password Manager board), passwordmanager repo, vs sibling task 481
type: pattern
date_integrated: 2026-08-26
tags: [duplicate-ticket, cherry-pick, todo-implementation, base-branch-policy, security-regression, passwordmanager]
relevance_to_jengo: A third resolution shape for "sibling task already solved part of my scope, unmerged" — distinct from stacking a PR on the sibling's branch (todo-stage-duplicate-ticket-stack-pr-on-sibling-branch.md) and from diffing an already-merged commit (duplicate-ticket-near-identical-id-feature-shipped-under-sibling-task.md).
---

# Cherry-pick a sibling's unmerged commit onto a fresh develop-based branch

## Core Claim
When a sibling task's own unmerged branch (a) sits at the *exact same base commit* as the
branch you are about to create, and (b) contains a single, clean, already-correct commit that
covers part of your task's scope, the right move is to `git cherry-pick <that commit>` onto
your own fresh `origin/<base>`-based branch — **not** to base your new branch on the sibling's
branch (`--base <sibling-branch>`, the pattern in
`todo-stage-duplicate-ticket-stack-pr-on-sibling-branch.md`).

This matters because the hard rule from `verify-migration-chain-fix-against-unmerged-predecessor-throwaway-worktree.md`
("always base on develop, never stack on an unmerged sibling") is easy to read as being in
tension with "don't re-derive already-correct work". Cherry-picking resolves the tension: your
PR still targets `develop` like every other PR, review order is independent either way, and if
the sibling's PR merges first, your branch's identical cherry-picked commit becomes a no-op
(clean fast-forward through identical diff text) rather than a conflict.

## Concrete Case
Task 481 (a credentials app, "API key integration tests") found and fixed an access-control regression in the read path (a scoping check silently lost in an earlier "apply from stash" commit). Its fix plus new integration test infrastructure landed as a single commit directly on top of the base HEAD, but stayed unmerged: PR creation was blocked by dead `gh` CLI auth across all available accounts.

Task 483 is the sibling task carved out to cover the *write*-path equivalent (the write endpoints lacked the same API-key check) plus audit logging. Its own acceptance criteria and testing section, however, describe the *whole* feature (including the read-path 403 behavior task 481 already fixed), so building task 483's branch from a plain `origin/develop` checkout would ship a branch that, in isolation, still lacked the read-path fix task 481 already solved.

Resolution:
```
git worktree add -b fix/483-... <path> origin/develop   # base is develop, per the hard rule
git cherry-pick 5f3bd5f                                  # sibling's commit, same base, clean apply
# ... then implement 483's own additional scope on top ...
```
The cherry-pick applied with zero conflicts (both branches forked from the identical commit).
This gave task 483's branch, standing alone: task 481's read-path fix + its test infra
(`ApiKeyIntegrationTestFactory`, `FakeEmailService`, `ApiKeySystemIntegrationTests`) to build on,
*and* the new write-path fix + audit logging + 12 new tests, satisfying 483's full acceptance
criteria independent of whether/when 481's own PR ever lands.

## Why Not Stack Instead
Stacking (`--base <sibling-branch>`) is correct when the new work's natural home *only exists*
on the sibling's branch (the seo-god case: a UI button on a component the sibling PR itself
introduced). Here, the write-path fix's natural home (`CredentialsController.cs`) exists on
`develop` already — task 483 didn't depend on anything task 481 *added* structurally, it only
wanted to avoid re-typing an already-correct diff. Stacking would have made task 483's PR
depend on task 481's PR merging first (recorded as a hard dependency), when no such dependency
actually exists. Cherry-picking has no such ordering requirement.

## When This Pattern Applies
- The sibling's unmerged branch has a **single commit** (or a small number of independently
  cherry-pickable commits) cleanly separable from unrelated later work on that branch.
- That commit's base is the **same commit** your new branch would fork from anyway (verify with
  `git merge-base <sibling-branch> origin/<base>` equals the sibling branch's parent, or simpler:
  `git log --oneline -1 <sibling-branch>~1` equals `git log --oneline -1 origin/<base>`).
- The sibling's fix is not itself under review-in-progress with unresolved changes-requested
  feedback (cherry-picking contested code just inherits the dispute).

If the sibling's branch has drifted behind current base (multiple commits behind, like the
`869ekut3y` branch encountered in this same session — 5 commits behind `develop` after a
later PR, "per-credential human approval gate", merged in between), don't cherry-pick from it:
its commit will not apply cleanly against current `develop`, and its own diff was computed
against a now-stale file version. Re-derive the fix fresh, referencing the stale branch's
*commit message and intent* only, the same way `ProjectsController.cs`'s existing
`IsApiKey()`/`GetApiKeyAllowedProjectIds()` pattern was used as the canonical reference (already
correctly on `develop`) rather than either stale branch's copy of the same idea.

## Actionable Takeaways
1. Before implementing a task whose scope overlaps a sibling's already-diagnosed, unmerged fix,
   check whether the sibling branch's tip commit and your own base are identical
   (`git log --oneline -1 <sibling-branch>~N` vs `git log --oneline -1 origin/<base>`) — if so,
   cherry-pick rather than re-derive or stack.
2. Confirm your own branch's `git log <base>..HEAD` after the cherry-pick still starts from
   `<base>`, not from the sibling's branch — this is what keeps both PRs targeting `develop`
   independently instead of creating a hidden merge-order dependency.
3. State the cherry-pick and its source commit explicitly in the PR description / ClickUp
   comment / `AGENT_PROGRESS.md`, so a reviewer merging either PR first understands why the
   other will show a clean no-op diff on the same lines instead of being surprised by it.

## Connections to Existing Knowledge
- `[[passwordmanager-apikey-scoping-regression-and-host-net8-gap-481]]` — the originating
  regression this pattern reused the fix for.
- `todo-stage-duplicate-ticket-stack-pr-on-sibling-branch.md` — the complementary "stack on
  sibling branch" resolution, for when the new work's home doesn't yet exist on `develop`.
- `verify-migration-chain-fix-against-unmerged-predecessor-throwaway-worktree.md` — the
  "always base on develop, never stack" hard rule this pattern satisfies without sacrificing
  reuse of already-correct sibling work.
- `duplicate-ticket-near-identical-id-feature-shipped-under-sibling-task.md` — sibling case
  where the equivalent fix was already *merged*; this doc covers the unmerged case instead.
