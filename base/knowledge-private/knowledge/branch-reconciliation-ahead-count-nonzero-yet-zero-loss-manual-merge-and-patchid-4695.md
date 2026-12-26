---
title: Branch reconciliation - "N commits ahead" is not "unmerged work" (manual merge tail commit, squash patch-id)
source: JengoWork task 4695 (TaskManager, <github-org>/taskmanager)
type: pattern
date_integrated: 2026-10-01
tags: [branch-reconciliation, git, clickup-refinement, taskmanager]
relevance_to_jengo: refines the "0 ahead = provably zero-loss" rule from task 4131 - the converse (ahead > 0 = keep) is false
---

## The gap

`branch-reconciliation-closed-pr-section-title-wins-check-tip-ancestry-first-4131` says: run
`git rev-list --count origin/<base>..origin/<branch>`, and 0 ahead = provably zero-loss delete. That is
sufficient but not necessary. On 4695 BOTH flagged branches were 1 commit ahead of every base and both
were still safe to delete. Treating ahead>0 as "keep / write a spec" would have wasted a refinement cycle.

## Two shapes that read as "1 ahead" but lose nothing

1. **Squash/rebase-merged hotfix** (`hotfix/startup-column-order`, PR #242 MERGED into `main`):
   the branch tip is not an ancestor of main because main got a new commit, not the old one. Proof:
   `git show <branchTip> | git patch-id --stable` equals `git show <prMergeCommit> | git patch-id --stable`,
   and `git diff origin/main origin/<branch> -- <touched files>` is empty. Also note the PR base was
   `main` while the repo default branch is `develop`; the merge commit was an ancestor of both.
2. **Manually merged, then PR closed** (`feat/4230-...`, PR #204 CLOSED, comment "Merged manually to develop"):
   the manual merge commit (`baa45db`) merged only the feature commit (`c18fda7`). The branch kept ONE more
   commit (`a9c07df`, itself a "merge develop" commit, parents = feature commit + an older develop) that never
   went to develop. Proof it is empty of unique value: `git diff <manualMergeCommit> <branchTip>` was 2 lines
   (`server.tool` -> `server.registerTool` for `move_task`, plus a trailing newline), and `git grep` on
   `origin/develop` showed develop's HEAD already has `server.registerTool("move_task"`. A plain
   `git diff origin/develop origin/<branch>` is useless here (hundreds of lines of unrelated drift because the
   tip is an OLD develop snapshot) - always diff against the manual merge commit, not develop HEAD.

## Procedure that worked (about 6 commands)

1. `gh pr view N --json state,mergeCommit,headRefOid,baseRefName` per branch.
2. Ancestry of the merge commit against BOTH `origin/main` and `origin/develop`.
3. If tip not an ancestor: patch-id compare (squash) or `git diff <manualMerge> <tip>` (manual merge).
4. Check no open PR uses the branch as head/base (`gh pr list --head/--base`) and not protected.
5. Delete with a lease on the verified tip: `git push origin --force-with-lease=refs/heads/<b>:<sha> --delete <b>`.
6. `git ls-remote --heads origin` to confirm; every survivor should be default or back an open PR.

## Auth note

On this host `gh` keyring for <ci-account> was dead and the ambient `GH_TOKEN` (<ambient-account>) cannot see the
private repo (404, not 403). `git credential fill` (protocol=https, host=github.com, username=<ci-account>)
returned a working token (verified with `gh api user`). Plain `git fetch/push` over the repo's own https remote
worked throughout. See `github-multi-account-workflow.md`. Do not `unset GH_TOKEN` to "fall back" - it just yields 401.

## Cross-links

`branch-reconciliation-closed-pr-section-title-wins-check-tip-ancestry-first-4131`,
`branch-reconciliation-scan-false-positive-squash-merge-3172`,
`branch-reconciliation-partial-supersede-recover-one-commit-3746`,
`dev-server-task-clone-cleanup-prove-squash-merged-via-github-commit-pulls-3830`.
