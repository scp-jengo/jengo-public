---
title: A predecessor gate names a PR number, but that PR stays open and conflicting while its content is already live
type: pattern
---

# A predecessor gate names a PR number, but that PR stays open and conflicting while its content is already live

A task declared a hard predecessor ("PR #N merged to main"). Two sessions blocked correctly because `gh pr view N` showed OPEN and CONFLICTING. On the third pass the state was unchanged, yet a direct check showed the gated model classes already existed on the main branch: `git show origin/main:<path>` contained them, and `git log --diff-filter=A -- <path>` traced them to one large squash commit whose body listed the same feature. The content had landed through another door, and the original PR object had become a zombie that drifted into permanent conflict.

Gap: predecessor checks that rely on PR state assume a 1:1 relation between the PR object and its content being live. Squash merges outside the PR flow, or superseding PRs, break that.

Heuristic: when a task names a predecessor PR and also names the concrete file, class, table or endpoint it gates, verify the content on the target base branch before trusting the PR state. If the named symbols exist, trace how they arrived and stop re-blocking. Closing the zombie PR is an optional cleanup and a separate decision.
