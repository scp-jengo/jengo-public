---
title: 'PR already exists' during your session signals a live concurrent session
type: pattern
tags: [agents, concurrency, github, pull-requests]
---

# `gh pr create` failing with "already exists" means a sibling session is live

## Case

A task had been dispatched three times without resolution. A watchdog found that a dead earlier session had committed and pushed a correct fix to a branch but never opened a PR. While the watchdog spent several minutes re-verifying (build, tests, a simulation sweep), a concurrent dispatch reached the same conclusion, opened the PR and posted its evidence. The watchdog's own `gh pr create` then failed with "a pull request for branch ... already exists".

## The signal

That exact error is a cheap, strong sign that a sibling session touched the same task inside your wall-clock window. It falls out of an action you were about to take anyway, so it is cheaper than polling git state on a timer. Treat it as a trigger to re-fetch the task comments and re-run the concurrent-session guard before posting anything.

## The remaining gap

"A sibling handled it" does not mean nothing is left. The sibling's PR had been opened against a branch that forked before another PR landed on the default branch, and its verification ran on the stale head. A PR can be seconds old and still behind. Check `git merge-base --is-ancestor origin/<default> HEAD` regardless of age. Here a clean merge of the default branch, a rebuild and a retest, pushed to the same branch, fixed the open PR without a second one.

## Remediation

1. On "already exists", re-fetch comments and compare before continuing.
2. If the sibling's evidence does not mention a merge-base check, do it yourself.
