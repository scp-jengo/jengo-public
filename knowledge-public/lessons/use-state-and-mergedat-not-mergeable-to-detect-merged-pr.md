---
title: Use `state` and `mergedAt`, never `mergeable`, to decide whether a PR is merged
type: lesson
tags: [engineering, review, process]
---

# Use `state` and `mergedAt`, never `mergeable`, to decide whether a PR is merged

A PR was merged correctly and the task moved to testing. About 50 minutes later a second check reported "PR is NOT merged, merge state UNSTABLE" and reverted the task to review. Re-checking showed `state=MERGED`, a `mergedAt` timestamp, and the merge commit as the branch head. GitHub cannot un-merge a PR.

Root cause: after a merge, `mergeable` and `mergeStateStatus` permanently read UNKNOWN, because there is nothing left to merge. A check that branches on `mergeable != "MERGEABLE"` treats a merged PR like an open, blocked one. The commit-status endpoint adds to the confusion by still reporting a failing check measured against the pre-merge head, which says nothing about whether the merge happened.

Rule: to answer "is this merged", read `state` and `mergedAt` (`gh pr view N --json state,mergedAt,mergeCommit`) before looking at any mergeability field.
