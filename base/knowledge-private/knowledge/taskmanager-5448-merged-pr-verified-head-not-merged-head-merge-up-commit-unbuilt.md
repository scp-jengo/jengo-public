# A merged PR's pass counts belong to its last verified head, not to the commit that landed (task 5448, PR #367)

Date: 2026-10-15. Repo: <github-org>/taskmanager. Dispatch: REVIEW on an already-merged PR.

## What happened
- PR #367 (shared by 5415, 5438, 5448, 4599) was verified at head 28274c5: build clean, API suite 2205/2205.
- Afterwards develop was merged into the branch (merge-up commit 3c16d33, 00:16) and the PR merged at 00:17+ (merge commit 423ac05) with no rebuild in between.
- The merge-up combined 5448's `string TaskType = TaskTypes.Auto);` with 5535's `string? BlockedUrl ... );` at WorkItemsController.cs:77-80, so the `WorkItem` record closes twice. 423ac05 does not compile (5 CS1001/1002/1003 errors).
- An earlier reconcile session wrote "merge commit is an ancestor of develop, code and tests present, suite not re-run" and moved on. That is a presence check, not a build check.

## How to spot it fast
1. `gh pr view N --json mergeCommit,commits` and compare the last commit the implementer verified (the comment that quotes pass counts) with the head that merged. Any merge-up commit after the verified one means the verification does not cover the merged tree.
2. Detached worktree on the merge commit, `dotnet build --no-incremental`. Parse errors (CS1002/CS1003 at a record or parameter list) mean two non-overlapping hunks each added a parameter at the same list end.
3. If the merged commit is red, build the last verified head too (28274c5 here: 0 errors, 153/153 on TaskTypeVersionGate, MergedInVersion, DodGate, TestingAcceptanceSeparation, MergedVersionReviewGate). That separates "feature is wrong" from "merge damage", which decides the verdict.

## Verdict pattern used
Content approved, status testing, review_confidence 66 (not higher: merged state cannot build or run), repair left to the owning ticket (5588 already refined with the exact lines). Do not fix develop from a review of one task when a dedicated repair ticket exists; scratch-only patches are fine for evidence but never committed.

## Gate facts seen this session
- PUT status=testing returned 422 `{"gate":"comment","missing":["comment"]}` until a NEW comment existed after the last status change; post the verdict comment first, then PUT score + status together (200, review_confidence echoed).
- The previous session's "moving on to testing" never landed for this reason; status stayed review.

Related: [[taskmanager-develop-red-layered-errors-parse-errors-hide-semantic-same-name-call-silently-dropped-5588]], [[taskmanager-develop-semantic-merge-breaks-stray-marker-test-file-cp1252-repair-pr-retarget-merge-5441]].
