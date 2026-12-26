---
title: Review check — graceful-degradation stub for a hard predecessor never swapped once that predecessor merges
source: JengoWork task 555, PR #679 (SEO God, brand-vs-link authority risk check)
type: pattern
date_integrated: 2026-08-21
tags: [code-review, seo-god, hard-dependency, graceful-degradation, stub-provider, merge-conflict-during-review]
relevance_to_jengo: adds a new numbered check to the seo-god/a client-platform-style review protocol — this exact shape (a stubbed dependency, deliberately documented as "swap this once X lands", where X lands during the SAME review session and nobody swaps it) had never been confirmed before.
---

# Review check — stub provider for a hard predecessor never swapped once that predecessor merges

## Core Claims

1. When a task's own acceptance criteria list a "REQUIRES: <predecessor task>" hard dependency,
   and the implementer ships ahead of that predecessor by wiring a permanently-unavailable stub
   behind the dependency's interface (with a doc comment literally saying "swap this in once the
   predecessor merges, it's a one-line DI change") — that stub is a promise, not a fact. It must
   be re-verified at review time, not trusted because the original implementation session
   reasoned about it correctly when it was written.
2. This is dangerous specifically because it produces ZERO signal that anything is wrong: the
   build is green, every test passes (the stub is exactly what the tests were written against),
   and the acceptance criteria that *don't* depend on the stub (link-authority scoring, caching,
   UI cards) are all genuinely, verifiably done. Only the specific quadrant/warning logic gated
   on the stub is permanently inert.
3. The predecessor merging is not a one-time event to check once — on a repo with a fast commit
   cadence, it can happen literally *during* the review session itself (confirmed here: `git
   compare` showed the PR's branch was `behind_by: 2` on the FIRST merge-conflict check, and after
   resolving that and pushing, a SECOND unrelated sibling PR landed before the mergeable check
   even returned, requiring a second merge round). A review that only checks "is the predecessor
   merged" once, early, can miss it landing moments later.

## Key Concepts

- **Hard-dependency stub pattern**: an interface (`IBrandStrengthProvider`) + a permanent-null
  placeholder implementation (`UnavailableBrandStrengthProvider`), registered via DI, specifically
  so a downstream feature can ship without blocking on an in-flight predecessor PR. This is a
  *correct* engineering pattern for unblocking parallel work — the failure mode isn't the pattern,
  it's nobody re-visiting the swap once the predecessor lands.
- **Silent-inert-feature bug**: unlike a crash or a failing test, a permanently-unavailable stub
  makes the checker's own graceful-degradation path (a required, tested acceptance criterion:
  "Works gracefully when brand signals unavailable ... shows partial state, no false risk claims")
  *itself* mask the bug — every test exercising the null-provider path passes, because it's
  testing the deliberately-shipped fallback, not the real integration.

## Key Relations

- A task's own "Dependencies: REQUIRES: X" line is a claim to re-verify at every review round,
  not just at the round where X was still open — the moment X merges, the relationship between
  this task and X flips from "correctly degraded" to "should be wired in, and currently isn't."
- This is the mirror image of the already-documented refinement-time pattern (see
  `seo-god-cluster-builder-ai-overview-badge-576-refined.md`, `seo-god-ai-visibility-forum-
  prompts-577-refined.md`: "predecessor task now merged, unblocked") — those catch a stale
  premise at *spec-writing* time. This is the same underlying event (predecessor unblocks)
  caught one stage later, at *review* time, on a PR that already shipped the correct stub.

## Architecture / Mechanism

`BrandVsLinkAuthorityRiskChecker.CheckAsync` calls `_brandStrengthProvider.GetBrandStrengthAsync`;
when it returns null the checker emits a permanent Info "brand signal data unavailable" finding
and returns early — it can never reach the quadrant-classification/warning branch. The doc
comments on both `IBrandStrengthProvider.cs` and `UnavailableBrandStrengthProvider.cs` already
spell out the exact fix: implement a real provider wrapping `BrandSignalService.GetBrandSignals
Async(websiteId, range, ct)`, mapping `dto == null || !dto.Connected || dto.Composite.NotEnough
Data || dto.Composite.Score == null` → null (still-partial state), else `BrandStrengthResult
(dto.Composite.Score.Value)`; then flip one DI line in `Program.cs`. `BrandVsLinkAuthorityRisk
Checker` and the caching layer need zero changes for that swap — it really is exactly as small
as the comment claims.

## Implications for Jengo

- **New review-protocol check** (candidate numbered addition to the seo-god/a client-platform
  review prompt, same genre as the fifty-plus `*-CHECK` entries already there): whenever a PR's
  own comments/doc-comments/AGENT_PROGRESS entry say "stubbed until predecessor task/PR X lands,
  swap is documented as trivial", grep for that predecessor's merge status FRESH at review time
  (not inherited from the implementer's own comment, which is necessarily stale by definition —
  it was written before X could have merged). If X has since merged, treat the still-stubbed
  wiring as a CHANGES REQUESTED finding, not a "note for later" — the stub was correct engineering
  when written, wrong to leave in place once its blocking condition is gone, and every acceptance
  criterion gated on it is otherwise silently permanently unmet.
- **Re-run the divergence check after every conflict-resolution push, not just once.** `develop`
  moving again between your merge-resolution push and GitHub recomputing `mergeable` is not an
  edge case on an active repo — plan for at least one extra round.

## Connections to Existing Knowledge

- [[hard-predecessor-at-review-not-merged-ship-behind-stub-interface]] — this is the direct
  follow-through this exact task's own Round 1 implementation predicted: that doc records the
  original, correct decision to ship task 555 behind the stub while task 556/PR #673 was still
  open; this doc records what happened three rounds later once 556 actually merged and nobody
  had performed the swap the stub's own doc comment promised.
- [[seo-god-cluster-builder-ai-overview-badge-576-refined]] — same "predecessor now merged,
  unblocks stale premise" event, caught at refinement time instead of review time.
- [[seo-god-ai-visibility-forum-prompts-577-refined]] — same event class.
- `knowledge/review-orthogonal-deferred-decision-not-a-merge-gate.md` and `knowledge/review-
  verify-deferral-target-actually-covers-deferred-sites.md` — sibling family of "a deferred
  claim is a claim to verify, not a fact to inherit" checks; this is the same principle applied
  specifically to a *dependency-unblocking* deferral rather than a scope/design deferral.

## Actionable Takeaways

- When reviewing any PR whose own history mentions "predecessor task X not merged yet, stubbed",
  always re-check X's live merge status as a first-class review step — regardless of how long ago
  the stub was written or how many review rounds have already passed with X still open.
- Prefer flagging this as CHANGES REQUESTED with the exact wiring fix spelled out (using the
  stub's own doc comment, if one exists, as the fix specification) over merging with a "follow-up
  task" note — unlike a true orthogonal deferred decision, this gap silently defeats the task's
  own stated acceptance criteria the moment it ships, which is squarely in-scope, not a
  proportionality call.

## Update — 2026-08-22, loop closed

The round-4 fix session implemented exactly the swap this doc predicted: new
`BrandSignalStrengthProvider` wraps `BrandSignalService.GetBrandSignalsAsync`, `Program.cs`'s DI
line flipped, `UnavailableBrandStrengthProvider` deleted. Confirmed the stub's own doc comment was
accurate down to the mapping logic — zero changes needed to `BrandVsLinkAuthorityRiskChecker`, the
classifier, or either UI card. The divergence-check prediction also held: TWO more sibling PRs
(557, then another) landed on `develop` during this single fix session alone, each requiring a
fresh merge-conflict resolution before the PR went mergeable again — on this repo's current commit
cadence, "check mergeable once after your fix" is not sufficient; expect to re-merge right up until
the moment before you actually push your final state. See
[[git-add-multi-path-pathspec-all-or-nothing-on-invalid-entry]] for a mechanical git gotcha hit
while staging this fix's commit.
