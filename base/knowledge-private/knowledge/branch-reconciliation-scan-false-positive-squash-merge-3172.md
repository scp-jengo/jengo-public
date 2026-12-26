---
name: branch-reconciliation-scan-false-positive-squash-merge-3172
description: JengoAGI's branch-reconciliation scan flags branches as "ahead of develop, at risk of being lost" even when they were already fully merged via a squash-style GitHub merge — verify via the PR API's merge_commit_sha, not raw git ancestry, before treating a flagged branch as unmerged work.
metadata:
  type: project
---

Task 3172 (coachingplatform/Coach OS) listed 3 branches as "ahead of develop with commits that
were never merged, no open PR" — `feat/1003-beheerder-chat`, `feat/968-embed-widget`,
`fix/stem-per-tenant`. All three were already fully merged: PR #26, #27, #35, all merged
2026-08-31/09-01. `git merge-base --is-ancestor <branch-tip> origin/develop` reports false
(branch tip is NOT a literal ancestor), but `git merge-base --is-ancestor <PR's
merge_commit_sha> origin/develop` reports true, and the branch's actual files/content are
confirmed present on develop. This is the standard signature of a GitHub "Squash and merge" —
the squash commit on the base branch is a new commit with the same net diff, not a fast-forward
descendant of the source branch, so raw ancestry checks miss it even though nothing was lost.

**Why:** The scan (rule-based, no LLM, per its own task description) evidently checks only
"ahead of develop" commit-count / ancestry and "no open PR" — it doesn't check whether a PR
existed and was merged (just closed without an open flag afterward, or the branch simply
wasn't deleted post-merge). This produces a false "at risk of lost work" alert for perfectly
normal squash-merge hygiene debt (forgetting to delete the branch after merge).

**How to apply:** Before treating any branch flagged by this scan as genuinely unmerged, check
the repo's GitHub PR history for a merged PR with that branch as `head` (`GET
/repos/{owner}/{repo}/pulls?state=all` filtered by `head.ref`, or search by branch name), then
`git merge-base --is-ancestor <pr.merge_commit_sha> origin/<base>` — if true, the branch is
superseded, not at risk; delete it and cite the PR number + merge commit in the reconciliation
comment. Only fall back to full manual diff/content inspection when no matching merged PR is
found. This generalizes to any repo using squash-merge as its default merge strategy (check
repo settings or just try the PR-lookup step first regardless — it's cheap and conclusive when
it hits).

A structural fix belongs in the scanner itself (jengo-agi's branch-reconciliation logic,
related to [[jengoagi-branch-reconciliation-scanner-2182-pr159-changes-requested]]): before
flagging a branch, check for a merged PR with that branch as head via the GitHub API, and skip
the flag (or auto-delete the branch) when one exists. Not fixed in this session — this task's
repo (coachingplatform) is unrelated to jengo-agi's own codebase.
