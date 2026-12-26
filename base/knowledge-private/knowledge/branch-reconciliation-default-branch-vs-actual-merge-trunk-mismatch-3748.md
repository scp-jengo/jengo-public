---
title: Branch-reconciliation ancestor check must use the repo's ACTUAL PR-merge trunk, not GitHub's reported default_branch
source: JengoWork task 3748, jengo-cloud-workspace, 2026-09-19
type: pattern
date_integrated: 2026-09-19
tags: [branch-reconciliation, github-api, git, jengo-cloud-workspace, clickup-refinement]
relevance_to_jengo: prevents a false NOT_ANCESTOR verdict from derailing an otherwise-clean branch-cleanup shortcut into an unnecessary refinement fallback
---

# Branch-reconciliation ancestor check must use the actual PR-merge trunk, not GitHub's reported default_branch

## Core Claims

1. The clickup-refinement skill's BRANCH-RECONCILIATION VERIFIED-SAFE CLEANUP CHECK instructs
   verifying each flagged branch with `git merge-base --is-ancestor <mergeCommit>
   origin/<default_branch>`, where `default_branch` is read from the repo (e.g. `gh repo view
   --json defaultBranchRef`).
2. On `<github-org>/jengo-cloud-workspace`, `defaultBranchRef.name` reports `main`, but every one
   of the 32 flagged branches' PRs (checked directly via `gh pr view <N> --json baseRefName`)
   actually targeted `develop` as their base branch. `develop` is the repo's real working
   trunk; `main` only gets synced from it periodically (manual or scheduled, not on every PR
   merge).
3. Checking 32/32 branches' merge commits against `origin/main` produced 31 clean
   `ANCESTOR_OK` results and exactly 1 false `NOT_ANCESTOR` (`feat/commerce-phase-a`, PR #72,
   merged 2026-09-18T20:57Z) — the most recently merged PR in the batch, merged after `main`'s
   last sync from `develop`. Re-checking the same merge commit against `origin/develop`
   confirmed `ANCESTOR_OK`.

## Key Concepts

- **GitHub's `default_branch`** is a repo-settings field (what a fresh clone checks out, what a
  new PR defaults its base to) — it is a *configuration* value, not necessarily the branch
  PRs are actually merged into in practice.
- **Actual merge trunk** is empirically observed from real PR `baseRefName` values, not
  assumed from `default_branch`.
- These two can silently diverge on any repo where `main` is kept as a slower-moving release
  line while `develop` (or another branch) is the fast-moving integration branch every PR
  targets — a common pattern across several Jengo-managed repos (see
  `jengo-cloud-workspace-foundation-pr-and-manual-deploy-1157.md`).

## Implications for Jengo

Before running the ancestor-check step of the BRANCH-RECONCILIATION VERIFIED-SAFE CLEANUP
CHECK shortcut (skill pitfall #218), spot-check 2-3 of the flagged PRs' `baseRefName` values
(`gh pr view <N> --json baseRefName`) rather than blindly trusting `default_branch` as the
ancestor-check target. If they disagree, use the branch PRs actually target for
`--is-ancestor`, not the repo's configured default branch.

This matters because the shortcut's own fallback instruction — "if even ONE named branch
fails verification... fall back to normal refinement... since that signals the scanner's
classification may be stale" — could otherwise misfire on a real edge case that has nothing
to do with scanner staleness: a legitimately merged branch checked against the wrong target
branch. Verifying the base branch first avoids a false stale-scanner diagnosis and an
unnecessary refinement-fallback round-trip for an otherwise completely clean 32-branch batch.

## Connections to Existing Knowledge

- `jengo-cloud-workspace-foundation-pr-and-manual-deploy-1157.md` — same repo, established
  that `develop` (via `feature/foundation`) carries real work and deploy is manual/separate
  from `main`.
- Skill pitfall #218 / `branch-reconciliation-verified-safe-cleanup-direct-backlog-execution-3628.md`
  — the shortcut this finding refines.

## Actionable Takeaways

- When running this shortcut on any repo, verify `baseRefName` on a couple of the flagged PRs
  before trusting `default_branch` as the ancestor-check target.
- A single `NOT_ANCESTOR` result against the assumed default branch is not immediately proof
  of scanner staleness — check whether the PR actually targeted a different branch first.
