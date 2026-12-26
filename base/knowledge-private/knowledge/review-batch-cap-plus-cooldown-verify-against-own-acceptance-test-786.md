---
title: Review — a batch-size-cap + per-batch-cooldown compounding effect can look like a regression but be the literal acceptance test
source: task 786 review session (SEO God, PR #847, owner/seo-god)
type: pattern
date_integrated: 2026-09-05
tags: [code-review, rate-limiting, velocity-guard, seo-god, false-positive]
relevance_to_jengo: Reviewer heuristic — prevents a wrong CHANGES REQUESTED verdict on a correct, intentional throttling design; complements the existing checklist of ~70 review traps already folded into the jengowork-review-task prompt.
---

# Review — batch-cap + per-batch-cooldown compounding effect: verify against the task's own acceptance test before flagging it as a bug

## Core Claims

1. When a PR caps a batch operation at a fixed size (e.g. `MaxBatchSize`) AND the SAME
   operation sets a cooldown timestamp after every successful call (even a partial one), a
   throwaway repro proving "the second call to finish a large batch is immediately
   cooldown-blocked" is easy to produce and easy to misread as an interaction bug the
   implementer missed.
2. Before writing that up as a CHANGES REQUESTED finding, re-read the task's own literal
   "How to test" / manual-test section. If it says something like "ship a batch, then ship
   again at once — expect 409 cooldown," that IS the acceptance criterion, not a symptom of
   a bug. The compounding effect for a batch larger than the cap is the direct, intended
   consequence of the same mechanism the test explicitly exercises for a batch of any size.
3. Corroborate the intent from the domain's own design docs, not just the task prose — in
   this case `docs/PSEO_VELOCITY_INTEGRATION_PLAN.md`'s field-report rule "R3: Inter-deploy
   cooldown — ≥48h between two consecutive deploys that publish content" and ADR 0014's own
   framing ("rules ... are specifically about pacing new page/post publishing") both confirm
   the cooldown is meant to gate every publish EVENT, not just "the first shipment of a
   sprint."

## Key Concepts

- **Batch-size cap**: a rule (`BatchSizeRule`/`MaxBatchSize`) limiting how many items one call
  may process — exists specifically to prevent a single enormous publish (spam-detection
  risk with search engines).
- **Cooldown-per-attempt**: a rule (`CooldownRule`) gating consecutive calls to the same
  resource by elapsed wall-clock time since the last successful attempt.
- **Compounding effect**: when a cap forces a large logical unit of work (e.g. a 50-post
  sprint) into multiple physical calls, and each call independently re-arms the cooldown,
  the logical unit's total completion time becomes `ceil(total / cap) × cooldown_period` —
  which can look shocking in isolation (a 50-post sprint now takes ~8-10 days instead of one
  click) but is exactly the point of a velocity/pacing guard.

## Key Relations

- A live throwaway test proving "call #2 throws COOLDOWN immediately after call #1 succeeds"
  is a fact about the code, not a verdict about correctness — the verdict requires comparing
  that fact against the task's OWN stated acceptance test, not just intuition about what
  "should" happen.
- This is a sibling check to the existing `PATTERN-CONSISTENCY-VS-EXPLICIT-NEW-AC` and
  `ORTHOGONAL-DEFERRED-DECISION` review checks already folded into the JengoWork review
  dispatch prompt — same family of "verify a surprising interaction against the explicit
  written spec before trusting your own instinct that it looks wrong."

## Architecture / Mechanism

In `SprintService.ShipBatchAsync` (task 786, PR #847):
```
var batchPosts = plannedPosts.Take(_velocityOptions.MaxBatchSize).ToList();
var blocked = await VelocityEnforcement.CheckAsync(_velocityGuard, _db,
    batchPosts[0].BlogPostId, sprint.WebsiteId, batchPosts.Count, ct);
if (blocked != null) { ... throw ... }
// ... ship batchPosts ...
if (shippedIds.Count > 0) {
    sprint.LastBatchShippedAt = DateTime.UtcNow; // re-arms cooldown for THIS sprint
    ...
}
```
Prior to this PR, `ShipBatchAsync` shipped the ENTIRE unshipped-planned-posts list in one
call (bounded only by the sprint's own page cap, not `MaxBatchSize`), so a sprint's first full
shipment never hit this compounding effect — cooldown only mattered on a RESHIP of the same
sprint after adding more posts later. Folding in the shared `BatchSizeRule` (this task's whole
purpose) changes that: now ANY sprint above `MaxBatchSize` (10) posts requires multiple calls,
each gated by the SAME 48h cooldown that used to only matter for reships.

## Implications for Jengo

- When a review turns up a surprising rate-limit/cooldown interaction via a live repro,
  the very next step (before drafting a CHANGES REQUESTED comment) is: re-read the task's own
  "How to test"/manual-test section verbatim, and check whether it already describes the exact
  interaction as the expected outcome. If so, this is confirmation the implementation is
  correct, not evidence of a bug — write it up as verification, not a finding.
- Corroborate with the domain's own design docs (ADRs, integration plans, "field reports")
  when available — they usually state the mechanism's INTENT in a sentence a code read alone
  can't recover ("pacing new page/post publishing," "≥48h between consecutive deploys").
- Delete the throwaway repro test before finishing the review regardless of the verdict — it
  proved a fact worth writing into the review comment, but it never belongs in the PR diff.

## Connections to Existing Knowledge

- Sibling to the ORTHOGONAL-DEFERRED-DECISION and PATTERN-CONSISTENCY-VS-EXPLICIT-NEW-AC
  checks already in the JengoWork review-dispatch prompt (both are "verify surprising code
  behavior against the task's literal written spec, don't trust instinct alone").
- Relates to `seo-god-velocity-guard-shared-rule-batch-size-generalization-786.md` (if/when
  written) for the sibling `SprintCapRule` generalization in the same PR.

## Actionable Takeaways

- Before flagging a rate-limit/cooldown/cap interaction found via a live repro as a defect,
  grep the task description for its own "How to test"/"Manual" section and check whether the
  interaction is already named there as the expected result.
- When available, corroborate against the repo's own ADR/design-doc/field-report language for
  the feature — it usually settles the intent question in one sentence.
