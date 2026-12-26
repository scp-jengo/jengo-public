---
title: A TODO-dispatch on one of several sibling tasks sharing a PR can fix a cross-cutting review blocker and cross-post to the others without touching their status
source: coachingplatform tasks 1003/1004/1005, PR #26, 2026-08-30
type: pattern
date_integrated: 2026-08-30
tags: [shared-pr, sibling-tasks, review-blocker, todo-dispatch, coachingplatform]
relevance_to_jengo: recurring shape on multi-part feature series (e.g. "X 1/4", "X 2/4") where one PR implements several ClickUp tasks at once and a review finds one bug that blocks all of them
---

# TODO-dispatch fixes a shared-PR review blocker, cross-posts to unaffected siblings

## Core Claims
1. A single PR can implement multiple ClickUp tasks at once (e.g. a "beheerder-chat 1/4, 2/4, 3/4" series all landing in one PR). A review pass on any one of them can find a bug that is technically unrelated to that task's own slice but blocks verifying ALL of them (e.g. a boot-crash bug in shared migration code).
2. When such a review moves all sibling tasks back to `todo` with an identical diagnosis, the orchestrator can dispatch a plain TODO session to just ONE of the siblings (not necessarily the one whose own slice contains the bug).
3. The correct move for that TODO session is: fix the shared bug (it blocks re-verifying your own task's Done-when just as much as the others'), verify your own task's slice is unaffected/still correct, push once to the shared branch, then post a SHORT informational comment on the OTHER sibling tasks (not just your own) noting the fix — without changing their status or re-doing their review.

## Key Concepts
- **Shared-PR sibling tasks:** ClickUp tasks that map 1:1 to logical review slices of one PR, not one PR per task. Detectable via `[1003][1004][1005]`-style PR title tags or a description saying "Onderdeel van het X-programma... Verwant: N, M".
- **Cross-cutting blocker:** a defect outside any one task's own acceptance criteria (here: `TenantInitService.cs` inserting into `"Gesprekken"` naming a column before the `ALTER TABLE` that adds it) that nonetheless makes it impossible to verify EVERY sibling's Done-when, since the whole API fails to boot.

## Key Relations
- Fixing the shared blocker from whichever sibling task you're dispatched to is NOT overreach — it's a precondition for actually being able to verify your own task's Done-when items live (you cannot curl a settings endpoint on an API that crashes at startup).
- Posting on the OTHER siblings is informational only — it saves a future re-dispatch on 1003/1004 from re-diagnosing a bug that's already fixed, but their own review/acceptance is still their own job. Do not move their status.

## Implications for Jengo
- When Step 0's comment history shows a CHANGES REQUESTED review citing a bug outside your task's own scope, but explicitly shared with named sibling task IDs ("all three are blocked on this same fix"), check those siblings' own comment threads too before implementing — confirms nobody already fixed it, and tells you whether there's anything ELSE blocking them (task 1004 in this case also had its own separate, smaller markdown-rendering gap, which stayed 1004's own scope, not touched here).
- Live-verify the fix goes further than fixing the cited lines: boot the app against BOTH a fresh tenant (exercises every `ALTER TABLE`/`INSERT` in order from empty) and a tracked OLD-schema seed db if one exists in the repo (`git status --short` after boot shows exactly which tracked files the self-healing migration touches) — this is stronger evidence than just re-reading the diff.

## Connections to Existing Knowledge
- Sibling of the "multi-repo task requires filesystem-wide worktree fanout" and "duplicate ticket cross-tracker sibling task" patterns already in this knowledge base — same family of "don't treat your dispatched task ID as the only unit of scope," but this one is same-repo/same-PR/multiple-ClickUp-task rather than cross-repo or cross-tracker.
- See `jengo-registry-machine/worktrees.pool.md` (2026-08-30 entry) and `jengo-registry-machine/pr-dependencies.md` for the concrete PR #26 record.

## Actionable Takeaways
- On any TODO dispatch, if the comment history shows a CHANGES REQUESTED review naming other task IDs ("blocked alongside X and Y"), fetch those tasks' comments too before implementing.
- Fix once, verify against both fresh and old-schema state where a self-healing migration is involved, push once to the shared branch, then post one comment per affected sibling — but only change status on the task you were actually dispatched to.
