---
title: Reviewing a PR stacked on an open base branch that another session is actively pushing to
type: lesson
tags: [engineering, review, process]
---

# Reviewing a PR stacked on an open base branch that another session is actively pushing to

A PR was intentionally stacked on a still-open sibling PR. `gh pr view <base> --json mergeable,mergeStateStatus` flipped between CONFLICTING and MERGEABLE on successive calls with a different head SHA each time. That is not GitHub's usual lazy mergeability cache (UNKNOWN settling to a stable value): the head was genuinely moving. `git worktree list` showed a live worktree on exactly that branch, a different session pushing while the review ran.

Treat mergeability fields as an unstable signal here. What to do:
1. Review the dependent PR's own diff against its actual base; it can be verified independently as long as its own head SHA is stable.
2. Do not merge it, since the base is still open and moving.
3. Set the task to blocked, name the dependency, and record which base head SHA was reviewed.

This differs from the two other stacked-PR cases: a base deleted after a squash merge (PR auto-closed), and a predecessor already squash-merged (stale cumulative diff).
