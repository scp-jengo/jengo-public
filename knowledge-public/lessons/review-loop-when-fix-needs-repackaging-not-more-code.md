---
title: Review loop: the reviewer asks for repackaging, the implementer agent resubmits the same PR
type: lesson
tags: [engineering, review, process]
---

# Review loop: the reviewer asks for repackaging, the implementer agent resubmits the same PR

When a reviewer posts "changes requested" with a remediation that is not a code change (cherry-pick onto a fresh branch, split the PR, rebase, open a new PR), an implementer agent often returns the same PR unchanged. The reviewer repeats the same verdict on the same head SHA, and status oscillates review, todo, review until a watchdog trips. The reviewer was right every time; the implementer's prompt treated "back in todo" as "write more code".

Example: a PR with 25 commits, only one of which was the actual fix, the rest unrelated scope.

Signature: reviewer comments contain a packaging verb ("cherry-pick", "rebase", "split", "supersede"); the same `headRefOid` across review cycles; mergeable is CONFLICTING; commit count far above what the task needs.

Remediation (do it, do not just describe it): fetch, branch fresh from the base branch, cherry-pick the task commit, push, open a new PR that says "Supersedes #old", close the old one with a comment, then move the task back to review with the new PR URL and head SHA.
