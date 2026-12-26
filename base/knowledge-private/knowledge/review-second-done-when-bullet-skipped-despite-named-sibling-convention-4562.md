---
title: Review found second Done-when bullet skipped despite task naming the exact sibling convention to copy (task 4562)
source: JengoWork task 4562 (JengoMail), PR #54 review, verified 2026-09-30
type: discovery
date_integrated: 2026-09-30
tags: [review, idor, jengomail, acceptance-criteria, changes-requested]
relevance_to_jengo: a diff can correctly fix the headline bug from a task description while silently skipping a second, separately-listed Done-when bullet, even when the task text points straight at the existing code that already implements it
---

# What happened

Task 4562 (a mail tool): a contact-detail lookup returned records across tenants
because its query had no owner filter at all. The task's Done-when had
two explicit bullets:
1. Scope by `p.OwnerEmail == me` (the actual IDOR fix, "matching the convention already
   used throughout `ProposalsController`").
2. **Additionally** scope by the requested `accountId` ("defense in depth - today it
   isn't scoped by account at all").

PR #54 implemented bullet 1 exactly as specified (one clean `Where` clause addition,
4 lines) and completely skipped bullet 2 — even though `ProposalsController.List`
(the exact sibling the task pointed at for bullet 1) already has a working
`if (accountId.HasValue) query = query.Where(p => p.AccountId == accountId);` a few
lines away in the same file family. The implementer read "matching the convention...”
as covering only the OwnerEmail half and didn't carry the second half of the same
sentence over.

# Why this is easy to miss on both sides

- The PR's own commit message and comment ("Added `p.OwnerEmail != null && p.OwnerEmail
  == me`... matching the guard already on every query in `ProposalsController`") reads as
  a complete, confident claim — it names the right convention and the right file, so a
  reviewer skimming the summary has no obvious reason to doubt it covers everything the
  task asked for.
- The "How to test" section's own seeded repro (two accounts, two owners, one proposal
  each, same contact email) happens to pass with ONLY the OwnerEmail filter, since the
  test scenario never gives one owner two accounts or shares an account across owners —
  so a literal run of the task's own suggested test would not have caught the gap either.
  Bullet 2 exists specifically for a scenario the task's own "How to test" doesn't
  exercise.

# Detection

Whenever a task's Done-when has more than one bullet and the PR's own diff/commit
message quotes language matching only ONE of them, treat that as a prompt to check the
other bullet(s) explicitly — do not infer "the convention was followed" from a
comment naming the right pattern once. Re-read the task's full Done-when list as a
checklist against the diff, the same discipline as the BULLET-TAG-VS-FULL-SPEC and
PATTERN-CONSISTENCY-VS-EXPLICIT-NEW-AC checks in the review protocol, but narrower:
here the second requirement wasn't a vague "and also handle X well" — it named the
exact sibling method and field to mirror, and the diff still didn't do it.

# Outcome

Sent CHANGES REQUESTED (review_confidence 90 — high confidence in the finding, not in
whether it'll get fixed cleanly first try) with the one-line fix (`&& p.AccountId ==
accountId` on the same `Where` clause) and file:line, posted on both the PR and the
task. See [[jengomail-dev-auth-bypass-sqlite-seed-verify]] for the seed pattern this
task's own verification recipe depends on (worth extending with a two-account-one-owner
case once the fix lands, so bullet 2 gets real test coverage this task's own suggested
harness currently misses).
