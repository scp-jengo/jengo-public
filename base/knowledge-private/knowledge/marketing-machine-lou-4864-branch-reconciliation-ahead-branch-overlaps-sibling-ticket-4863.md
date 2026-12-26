---
name: marketing-machine-lou-4864-branch-reconciliation-ahead-branch-overlaps-sibling-ticket-4863
description: Board 86 branch-reconciliation task 4864 - the single unmerged branch (feat/4519-deploy-version) already implements most of the same-day auto ticket 4863 (deploy version tracking); check unmerged branches before refining a sibling "add X" ticket
metadata:
  type: project
---

# 4864 branch reconciliation vs 4863 version tracking (2026-10-04)

1. Auto-intake created two tickets the same day from different scanners: 4863 ("no version mechanism",
   version-tracking-check) and 4864 (branch reconciliation). The branch in 4864,
   `feat/4519-deploy-version` (task 4519, pushed 2026-10-01 over SSH because no GitHub token worked, so no PR
   was ever opened), already makes /api/health report the commit SHA and makes deploy.py stamp it.
   4863 was refined first without seeing it; a corrective comment was added to 4863, not a re-PUT.
2. Verified with git alone (the <ci-account> gh token returns 401): branch merges cleanly into develop
   (`git merge-tree --write-tree`), "already merged" branch had 0 commits ahead so it was deleted, and the
   three closed-PR branches are squash-merged (commits are ancestors of develop) but still differ in content,
   so they were left for a human.
3. Lesson: before refining an "add mechanism X" ticket, `git branch -r` + `git log origin/develop..origin/<branch>`
   for a branch with the same task number or topic. Related:
   [[marketing-machine-lou-board86-dependency-chain-and-demo-walkthrough-refinement-4858]].
