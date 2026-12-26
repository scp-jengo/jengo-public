---
title: Retarget PR base before merging when task specifies a different branch
source: task 869cyxme4 (Merge & verify: Real-time SEO content scorer sidebar)
type: ops pattern
date_integrated: 2026-04-19
tags: [orchestration, merge-and-verify, git, github, pr-base, seo-god]
relevance_to_jengo: Merge-and-verify tasks state the merge target explicitly; if a prior agent created the PR against the wrong base (common on seo-god where main lags develop), a naive `gh pr merge` lands the work on the wrong branch and silently diverges main from develop even further.
---

# Retarget PR base before merging when task specifies a different branch

## Core Claim

Before running `gh pr merge <N>` on a merge-and-verify task, compare the PR's `baseRefName` to the target branch named in the ClickUp task description. If they differ AND the task's target is the repo's `default_branch`, retarget the PR first with `gh pr edit <N> --base <target>`.

## Observed Case

- ClickUp task 869cyxme4 said: *"Merge PR #455 in develop"*
- `gh pr view 455 --json baseRefName` returned `main`
- Repo default branch: `develop` (seo-god convention)
- `main` was 19 commits behind `develop`; merging to `main` would have pushed the feature onto the release-pointer branch and skipped develop entirely

## Mechanism

On seo-god specifically, the WordPress/plugin feature branches are often cut from an older `main` snapshot or an agent cloned without setting upstream. The default base on `gh pr create` is then `main`, which looks correct in isolation but breaks the develop-first flow:

- `develop` = active integration branch (all feature merges land here)
- `main` = release pointer (updated from `develop` via a periodic "release: develop → main" PR, e.g. PR #464, #465)

Merging a feature PR directly to `main` bypasses develop entirely, then the next release-merge PR tries to bring develop → main and either conflicts or silently drops the new feature.

## Actionable Takeaways

1. Parse the task description for the phrase "merge ... in <branch>" or "target ... <branch>". That is ground truth.
2. Read `baseRefName` from the PR. If mismatch:
   ```
   gh pr edit <N> --repo <owner/repo> --base <target>
   ```
3. Re-check `mergeable` and `mergeStateStatus` after retarget — the rebase window can turn MERGEABLE into CONFLICTING if the branch had drifted.
4. For seo-god, the default assumption is `develop`, not `main`, for any feature merge. `main` is reserved for release-promotion PRs.

## Relationship to CI Billing Rule

When `mergeStateStatus == UNSTABLE` post-retarget with all ~2-4 s empty-step failures, that is still the GitHub Actions billing block. Proceed with merge using `--merge` (not auto-merge, which the billing block also disables). This session merged successfully in that state.

## Connections to Existing Knowledge

- `default-branch-verification.md` — same underlying issue (main ≠ live) but for file *reads*. This doc covers *writes* (the merge itself).
- `github-actions-billing-failure-signature.md` — billing rule applies equally to retargeted PRs.
- `squash-merge-commit-bundling.md` — choice of merge strategy (this session used `--merge` to preserve history consistent with recent develop merges #462, #466).
