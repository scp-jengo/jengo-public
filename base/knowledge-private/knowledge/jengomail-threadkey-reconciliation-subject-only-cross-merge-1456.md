---
title: JengoMail — subject-only ThreadKey reconciliation cross-merges unrelated customers' threads
source: task 1456 (JengoWork board 37, JengoMail), 2026-09-14, PR #20 review round 2
type: discovery
date_integrated: 2026-09-14
tags: [review-checklist, correctness, jengomail, regression-from-fix]
relevance_to_jengo: a new review-checklist pattern - a targeted fix for one bug can drop a
  disambiguating field entirely (instead of relaxing it correctly) and introduce a worse bug
---

# Fixing an under-merge by removing the disambiguator entirely can create an over-merge

## Core Claims

1. PR #20's round-1 review (see `jengomail-threading-1456-pr20-changes-requested.md`) found that
   replies with real References/In-Reply-To headers never rejoined a pre-existing conversation
   whose rows were frozen on the old `subj:<subject>|<domain>` fallback key. The round-2 fix
   (`MailSyncService.ReconcileStaleFallbackThreadKeyAsync`, `MailSyncService.cs:214-226`) added a
   migration step: whenever a message resolves a header-chain key (`ref:...`), look up any
   existing row in the same account+folder still on the fallback convention with a matching
   **normalized subject** and rewrite its ThreadKey onto the new key.
2. The fix intentionally dropped the `domain` half of the fallback key from the match, reasoning
   (in its own doc comment) that a genuine back-and-forth conversation alternates senders (the
   customer's domain on the root message, the account owner's own domain on the reply) — so
   requiring the reconciling item's own sender domain to equal the frozen row's domain would miss
   the exact case the fix exists to solve.
3. That reasoning is correct as far as it goes, but the actual fix over-corrected: it dropped
   domain matching **entirely**, matching purely on `"subj:<normalized-subject>|"` as a string
   prefix. Two completely unrelated people emailing the same generic subject line (e.g. "Offerte",
   "Vraag", "Factuur" — all plausible, common Dutch business-email subjects) now get silently
   merged into a single thread the moment **either** of them sends a reply with real header data.
4. Verified live, not just by static reading: added a throwaway xUnit test (two customers,
   `[email removed]` and `[email removed]`, both with subject "Offerte", a real-header reply
   arriving only for klant1) that failed — `page.Total` was 1 instead of the expected 2 — proving
   klant2's unrelated thread got swept into klant1's. Reverted the throwaway test before finishing
   the review (not part of the PR).

## Generalized Check (candidate checklist addition)

When a diff RELAXES or REMOVES a disambiguating field from an existing match/lookup — because
that field was ALSO, incidentally, preventing a legitimate case — check whether the field was
serving TWO purposes: (a) the one the fix's own reasoning names, and (b) an unstated one (keeping
otherwise-unrelated records apart). Removing a multi-purpose guard to fix purpose (a) can silently
break purpose (b). The correct fix is usually not "drop the field" but "check the field against a
WIDER but still correct set" (here: match against the new message's own To/Cc recipient domains
too, not just its From domain, since a reply's real correspondent set spans both directions of the
conversation) — narrowing/widening what's compared, not deleting the comparison. Verify live with
a two-unrelated-parties-sharing-the-generic-value repro, not just the single legitimate case the
fix's own test suite covers.

## Fix Direction (as posted to the PR author)

Migrate a stale fallback-keyed row only when its frozen domain actually overlaps with the new
message's participants — i.e. the stale row's domain equals either the new item's `FromAddress`
domain or one of its `To`/`Cc` domains — instead of matching on subject alone.

## Connections
- Sibling pattern to [[review-fail-open-default-reopens-same-day-safety-fix-869edvxrr]] and the
  SHARED-SNAPSHOT-REUSE-FOR-NEW-PURPOSE / FAIL-OPEN-DEFAULT-ON-EXISTING-RECORDS checks already in
  the review-dispatch checklist — same family (a targeted fix for one gap silently reopens or
  creates a different gap), but the specific shape here (a field REMOVED for good reason but
  removed too broadly) hasn't been named as its own checklist entry yet.
- `jengomail-threading-1456-pr20-changes-requested.md` — round-1 finding this fix addresses.

## Actionable Takeaways

- Next JengoMail review touching `MailSyncService.ReconcileStaleFallbackThreadKeyAsync` (or any
  future PR fixing this cross-merge bug): confirm the fix checks participant-domain overlap, not
  just subject, and re-run (or re-add) the two-unrelated-customers repro before approving.
- Worth adding as a named entry in the review-dispatch checklist (`AgentCoordinator.cs`,
  BuildReviewTaskPrompt) if this shape recurs on another repo — not added this session given the
  size of that file and the cost/risk of a large prompt edit for a single-occurrence finding.
