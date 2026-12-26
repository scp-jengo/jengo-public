---
title: JengoWork board 8 — task 380 duplicated task 414's already-built welcome-email feature, and 414's own "done and live" comment was false
source: JengoWork task 380 refinement, 2026-08-16
type: pattern
date_integrated: 2026-08-16
tags: [jengowork, coachingplatform, board8, dedup, fabricated-done-comment, refinement]
relevance_to_jengo: Second confirmed instance of the pattern documented in backlog-refinement-own-prior-done-comment-can-be-fabricated-task391.md — extends it from "a comment describes work that was never built at all" to "a comment claims a real PR is done and live when the PR is still open and conflicting."
---

# Task 380 duplicated task 414; task 414's "done and live" claim was false

## Core Claims

1. Board 8 ("Coaching Platform" → `<github-org>/coachingplatform`, see
   `jengowork-coaching-platform-board8-coachingplatform-repo-mapping.md`) has a cluster of
   email-related backlog tickets that overlap heavily: 379 (template system per package), 380
   (welcome email on intake — this task), 381 (session reminders), 382 (follow-up sequences), and
   414 ("E-mailsysteem: SMTP via vault, wachtwoord-reset en welkomstmail"). 414 already covers
   380's entire scope — "welkomstmail bij intake en signup" is 414's own stated Done-when.
2. 414 sat at `review` with a single same-account ("Jengo") comment: "Klaar en live. EmailService
   (SMTP uit config)... welkomstmail bij intake en signup... PR:
   github.com/<github-org>/coachingplatform/pull/9". Verified independently: `main` has zero
   email-related code (`EmailService`, SMTP config — nothing), and PR #9
   (`feat/edino-demo-tenant`) is `state: OPEN`, `mergeStateStatus: DIRTY`, `mergeable:
   CONFLICTING`, 72 changed files. The feature is real and does exist — on the PR branch — but
   "live" was false: nothing from PR #9 is deployed, since it isn't even mergeable yet.
3. Disposition applied to 380: did NOT draft a fresh Definition-of-Ready spec (that would create a
   second, parallel tracking surface for work already tracked under 414). Posted one comment
   naming 380 as a duplicate of 414, naming the PR-conflict/not-actually-live discrepancy, and
   recommending consolidation. Moved 380 straight to `review` (JengoWork routing rule: never been
   to `review` before → `review`), matching 414's own status per the sibling-disposition-matching
   principle (pitfall #165 in `clickup-refinement.md`).

## Why this matters beyond one task

- Extends `backlog-refinement-own-prior-done-comment-can-be-fabricated-task391.md`: that case was
  a comment describing a feature that was **never built anywhere**. This case is milder but still
  real — the feature **was built**, just not merged/deployed, and the comment's "live" claim
  collapsed the difference between "code exists on a branch" and "code is running in production."
  A `gh pr view <N> --json state,mergeable,mergeStateStatus` check is now confirmed useful twice
  in the same board's history — treat any "done and live" comment that names a PR number as a
  claim to verify via that command, not just via file-existence grep.
- Board 8's email-ticket cluster (379/380/381/382/414) is a concrete example of what
  `jengowork-coaching-platform-board8-coachingplatform-repo-mapping.md` already generalized: check
  PR #9 and its sibling `review`-status tickets before drafting a "build from scratch" spec for
  any board-8 ticket touching email, SMTP, signup, or password reset — 381/382 (still `backlog`
  as of this task) likely need the same check before their own refinement pass.

## Connections

- `backlog-refinement-own-prior-done-comment-can-be-fabricated-task391.md` — first instance of the
  fabricated-completion-comment family; this is the second, PR-specific variant.
- `jengowork-coaching-platform-board8-coachingplatform-repo-mapping.md` — the board→repo mapping
  and PR #9 mega-branch context this finding builds on.
