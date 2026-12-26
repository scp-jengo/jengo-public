---
title: Task whose behaviour another task's open PR already delivers (5546 / PR #344): verify the PR in a detached worktree, then park as blocked
source: task 5546 TODO dispatch (TaskManager, 2026-10-14) - "Auto-advance approved tasks to the next lane (Review -> Testing)"
type: pattern
date_integrated: 2026-10-14
tags: [taskmanager, jengowork, sibling-pr, blocked, comment-gate, confidence-score]
relevance_to_jengo: any TODO dispatch whose ask is named as "also delivers task N" in another task's open PR
---

# What happened

Task 5546 (Approve on a Review-lane hold should continue the task to Deployment/Testing) reached `todo` with two fake
comments on it ("Implementation summary", "Review passed", scores 80/85/85, no code anywhere) and three later
"Jengo" corrections saying: do not build a parallel branch, the behaviour is part of PR #344 (task 5540).
PR #344's commit 80dd132 and body already name 5546 and carry a dedicated Review-lane test.

# The routine that worked (no code written, ~15 tool calls)

1. Read the whole comment thread first - the corrections were the actual spec for this dispatch.
2. `git fetch origin "+refs/pull/344/head:refs/remotes/origin/pr-344"`, then a DETACHED worktree from it
   (`git worktree add --detach C:/projects/taskmanager-<id> origin/pr-344`), never the other task's own worktree.
3. `dotnet build TaskManager.Api.Tests --no-incremental`, then only the PR's test class:
   `--filter FullyQualifiedName~ConfidenceAutomationApiTests` -> 24/24 incl. the 5546 test.
4. Compare the PR with the task's own numbered spec points one by one (here: all 4 covered; "failing review_confidence
   still needs a human" == the Approve click itself).
5. Trial-merge develop in the throwaway worktree (`git merge --no-commit --no-ff origin/develop`, list `--diff-filter=U`,
   `--abort`): only AGENT_PROGRESS.md conflicts, GitHub shows CONFLICTING/DIRTY.
6. `git -C <other task worktree> status --short`: uncommitted edits there = a live session on the PR, so do not push to it.
7. Remove the throwaway worktree.

# Status mechanics learned

- `PUT status=blocked` from `todo` returns HTTP 422 `{"gate":"comment",...}` until YOUR OWN comment explaining the move is
  posted first (a comment by someone else does not count). Post the comment, then PUT. (Same gate as task 750 / 3629.)
- Parking lanes (feedback, blocked, needs input) have no confidence stage (`BackwardTransitionMap.StepOf` = null), so a
  score written while parked cannot raise a write-time hold. In `todo` it can: a sub-threshold implementation_confidence
  written there would hold the task. So: move first, then write the honest score.
- Only the own-stage score (implementation_confidence) was overwritten (80 -> 55). The fake review 85 / test 85 belong to
  other stages and were left, with a sentence in the comment saying they are not from real review or testing.

# Reuse

When the only thing missing is another task's PR merging: do not duplicate code, do not merge another task's PR from a TODO
dispatch (its real review has not happened), post one comment with the verified evidence + the merge blockers
(conflict, active session), park as `blocked`. After the merge: re-run the named test on develop and move the task on.
Related: taskmanager-5540-approved-hold-not-remembered-accepted-score-per-field-fix-pr344.md,
jengowork-epic-todo-dispatch-drive-children-unblock-comment-before-move-gate-3629.md.
