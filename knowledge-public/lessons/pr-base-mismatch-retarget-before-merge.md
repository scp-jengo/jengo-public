---
title: Retarget the PR base before merging when the task names a different target branch
type: pattern
---

# Retarget the PR base before merging when the task names a different target branch

Before running `gh pr merge <N>` on a merge-and-verify task, compare the PR's `baseRefName` with the target branch named in the task. In one case the task said to merge into `develop`, but a previous agent had opened the PR against `main` (the default of `gh pr create` when branches were cut from an old snapshot or upstream was not set). `main` was 19 commits behind `develop`; merging there would have put the feature on the release-pointer branch and skipped the integration branch, so the next release PR would conflict or silently drop it.

Steps:
1. Treat the task text ("merge in <branch>") as ground truth.
2. Read `baseRefName`. If it differs: `gh pr edit <N> --repo <owner/repo> --base <target>`.
3. Re-check `mergeable` and `mergeStateStatus` afterwards; retargeting can turn MERGEABLE into CONFLICTING if the branch drifted.
4. In a develop-first flow, feature merges land on `develop`; `main` is only for release-promotion PRs.

Related: choose the merge strategy deliberately (a merge commit versus squash) to match recent history, and remember that a CI that fails in a couple of seconds on every step usually indicates a billing or runner problem, not your change.
