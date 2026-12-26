---
title: Task PR scope creep when branch is created off main instead of develop
source: ClickUp task 869dfmwnx (MVP-1.3) — PR #518 review session, 2026-05-28
type: orchestration-pattern
date_integrated: 2026-05-28
tags: [orchestration, pr-review, branch-hygiene, scope-detection]
relevance_to_jengo: Lets the review orchestrator catch a class of "tiny task, huge PR" review traps before approving them.
---

# Task PR scope creep from wrong base branch

## The pattern

A ClickUp task says "5-minute fix: add one line to `.gitignore`." The PR opens for review. From the PR description it looks fine: title, body, and acceptance-criteria checklist all match the task.

But the PR is **25 commits / 33 files / +2184 −994 lines**. The author's branch was created from `main`, not `develop`. `main` was 24 commits ahead of `develop` at branch-cut time, so merging the PR would land a full `main → develop` sync under a title that only advertises the one-line fix. Each of the 24 extra commits is its own piece of unrelated work (image-generation API migration, content-calendar UI changes, deploy scripts, doc rewrites, controller refactors, DB-reset logic, etc.) that deserves its own review against its own acceptance criteria.

The acceptance criteria for the task are technically met. Reviewing strictly against the task's three AC boxes would green-light a 25-commit unannounced sync.

## How to detect (cheap, mechanical)

Before issuing the verdict on any review-status task PR, run:

```
gh api repos/<owner>/<repo>/compare/<base>...<head> --jq '{ahead_by, behind_by, total_commits}'
gh api repos/<owner>/<repo>/pulls/<N>/files --jq '[.[] | .filename] | length'
```

Then sanity-check:

- Task estimate says ≤30 min and PR has >5 files OR >300 lines changed → scope mismatch suspected.
- `ahead_by` >> the commits the task description mentions → branch was cut off the wrong base.
- The commit list contains anything not attributable to this task slug → unannounced bundled work.
- PR title + body describe only the task, but file list spans unrelated areas → unannounced bundled work.

## How to act

Verdict: **CHANGES REQUESTED — scope mismatch**, not "APPROVED with notes." Reasoning:

- The task author may not realize the branch was cut from main. Surfacing it gives them a clean fix.
- The 24 extra commits represent real, sometimes-completed work, but each needs its own acceptance check. Bypassing that = silent landing of significant changes.
- A bundled main→develop sync is a legitimate operation, but it deserves its own task, title, and review. Disguising it inside a 5-minute hygiene PR is the antipattern.

Offer two paths in the review comment:

1. **Single-commit retry (recommended):** branch fresh from develop, `git cherry-pick <task-commit-sha>`, push, open new PR, close old as superseded. (No rebase — respects `feedback_no_rebase`.)
2. **Split:** retitle the existing PR `chore: sync main → develop`, rewrite the body enumerating every commit, open a separate clean PR for the task.

## Adjacent rules already in the orchestration

- `feedback_no_rebase.md` — do not propose `git rebase` as the fix. Cherry-pick to a fresh branch is the substitute.
- Acceptance-criteria meeting is necessary but not sufficient. Scope appropriateness is an unwritten AC for every task PR.
- Pre-existing CI failures (same job failing on the base branch) remain non-blocking — confirmed again this session via `gh run list --branch develop`.

## Pointer for future-Jengo

When a task PR's `additions+deletions` exceeds the task's stated estimate by more than ~10× — pause and run the scope-creep check above before reading the diff line-by-line. The diff itself can look fine commit-by-commit; the problem is at the branch-base layer, not the commit layer.

## Amplification: scope creep generates semantic merge conflicts (PR #521, 2026-05-28)

Second instance the same day — MVP-1.1 stale-job recovery (task 869dfmwn6). Same shape as PR #518: tight task, bloated PR (39 files, 18 unrelated commits ahead of develop, one of which was an old `ca5ccdf Fix DataProtection E: drive path and profile generation fallback to SQL`).

New wrinkle to add to the detection check:

- **If a bundled-in unrelated commit touches a file that develop's recent merged PRs also touched, the PR auto-blocks itself with a semantic CONFLICTING state.** In this case develop's PR #519 (`fix(profile): gate generation on actual imported rows, not DocumentStore`) had already shipped a *better* version of the same DocumentStore fallback — added a pre-flight `hasContent` gate on Pages/BlogPosts/Products, Products in the SQL fallback, improved error messages. Accepting the PR side of either conflict hunk would silently revert #519.

- This means the scope-creep cost is not just "extra review burden." It actively **destroys parallel work** unless the reviewer notices and resolves manually. The smaller the team and the higher the parallel PR throughput, the bigger this cost.

- Detection signal to add: when `mergeStateStatus == "DIRTY"` AND the conflicting file is **not** in the task's described scope, that's near-conclusive evidence of scope creep + collision. Cherry-pick-to-fresh-branch is still the right ask.

- Don't try to auto-resolve the conflict by accepting develop's side ("their version is better, just take it"). That hides the scope problem and makes the task PR a stealth carrier of partial reverts.

Connected: [[orchestrator-review-status-reque-loop]], [[refinement-orchestration-context-vs-task-body-vs-repo]], [[squash-merge-commit-bundling]]
