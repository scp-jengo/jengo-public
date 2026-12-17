---
title: A review fix can be committed, documented as verified, and still never pushed
type: pattern
tags: [git, worktree, agents, review]
---

# A fully committed review-round fix that never reached the PR

## What happened

A PR got "changes requested" for an ownership-scoping bug (a delete checked the parent's ownership but removed the child through a global unscoped lookup). An earlier session fixed it, added regression tests, merged the default branch, and wrote a progress-log entry claiming "Verified, all tests pass, nothing outstanding". It never ran `git push`: the session was a long multi-task run that was interrupted before the final push and task-update step.

From the tracker, the task sat untouched with only the original review comment, and the PR still showed as conflicting. The real fix existed, committed, in a worktree.

## Why it is easy to miss

- A progress-log "Verified" line is only as trustworthy as any other self-report; it is not evidence that the commit left the machine.
- `git status --short` shows a clean tree, which reads as "nothing happened here". It does not show "ahead of origin by N commits" unless you look.
- The default branch kept moving, so a second merge was needed, which made the task look like it needed much fresh work.

## Detection

```
git status        # look for "ahead of 'origin/<branch>' by N commits"
git fetch origin <branch> && git log origin/<branch>..HEAD --oneline
```

## What to do

1. Re-verify the claimed fix in the code yourself.
2. Push.
3. Re-check mergeability; merge again if needed (high-velocity repos can take two rounds).
4. Rebuild and rerun the full suite on the actual merged head, not on stale pre-push numbers.
