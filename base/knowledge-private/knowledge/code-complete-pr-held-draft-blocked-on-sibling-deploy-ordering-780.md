---
title: Code-complete PR held as draft + task blocked when a sibling task declares a deploy-ordering dependency mid-session
source: JengoWork task 780 / PR #721 (seo-god) + sibling task 784 refinement comment 2713, 2026-08-26
type: pattern
date_integrated: 2026-08-26
tags: [routing, blocked, draft-pr, deploy-ordering, jengowork, dependency-api, seo-god, review-flow]
relevance_to_jengo: The review flow couples review with merge, and seo-god's develop auto-deploys. A PR that is correct on its own terms but known to regress production unless a sibling lands with it must be mechanically un-mergeable (draft) and its task parked in a terminal, non-requeuing status (blocked) - not moved to review with a warning in prose.
---

# Code-complete PR held as draft + task blocked on sibling deploy-ordering

## What happened
1. Task 780's review-round-1 fix was pushed, develop merged twice, PR #721 MERGEABLE, all evidence collected - the normal path would be `gh pr ready` + `review`.
2. The unconditional PRE-POST RACE RE-CHECK (fresh GET of comments right before posting) surfaced a 4th comment that did not exist at Step 0: the session refining sibling task 784 had posted "with PR #721 as written, every website that never used the Sprint Planner hard-fails SprintCapRule ... 409 on article publish buttons (no override UI) ... auto-publish job defers every scheduled post forever. Land 784 before or together with #721 - do not deploy #721 on its own."
3. That risk was already known and documented in round 1 (ADR 0014 "known rollout risk", recommended monitoring) - but round 1 mis-rated it as a monitor-first policy question. 784's refinement re-rated it correctly: it is a deterministic 100% failure for a whole class of customers, and server-side enforcement removes the client-side override escape hatch on two pages.

## Decision
- Keep the PR's scope (the reviewer only asked for the batch fix; 784 is a separately refined task - folding its fix in would duplicate work another session may already be dispatched on).
- `gh pr ready --undo` (back to draft) + a `> **DO NOT MERGE ALONE - requires task 784**` block at the top of the PR body. Draft is the mechanical guard: `gh pr merge` refuses drafts, so a LOOP-BREAKER/review-agent merge cannot ship it by accident.
- Task status `blocked` (terminal for the orchestrator, no re-queue), NOT `review` (review -> merge -> auto-deploy) and NOT `needs input` (nothing is needed from a human; the blocker resolves itself when 784 lands).
- Cross-link comment on 784 telling whoever lands it exactly what to do afterwards (mark #721 ready, drop the note, move 780 to review).

## Gotchas
- JengoWork does NOT implement ClickUp's `POST /task/{id}/dependency` (HTTP 405). Record the dependency in the comment text and, if the series is tracked, in `jengo-registry-machine/pr-dependencies.md`. Do not report "dependency added" on the strength of a 405.
- The PRE-POST RACE RE-CHECK is what caught this; a session that skipped it would have moved the task to `review` minutes after a sibling explicitly said not to. Treat a NEW comment appearing at that check as a hard stop to re-read, not just a duplicate-conclusion filter.
- The CRITICAL REQUIREMENT "PR must not be draft when task moves to review" is consistent with this: the task is not moving to review.

## Connections
- `multi-tenant-background-job-feeds-per-tenant-limit-platform-wide-count-780.md` - the round-2 fix that was complete when this decision was made.
- `fresh-concurrent-dispatch-race-at-closing-comment.md` - same re-check, different outcome (there: skip a duplicate comment; here: change routing).
- `review-merged-code-external-dependency-blocker-routes-to-blocked.md` - same `blocked` reasoning applied pre-merge instead of post-merge.
