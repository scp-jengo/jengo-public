---
title: SEO God — the MetaDescription guard sweep terminates at round 6 (7 real write paths); a live-write-path vs. planning/suggestion-surface discriminator closes the search
source: JengoWork task 1324, PR #824 (owner/seo-god), review round 6
type: pattern
date_integrated: 2026-09-03
tags: [review-pattern, seo-god, meta-description-guard, parallel-implementation-path-ungated, scope-discriminator]
relevance_to_jengo: gives the next "close every write path for field X" sweep a positive stopping condition instead of an open-ended "keep finding one more per round" loop — the search terminates once every remaining `.MetaDescription =` write site is classified as either a real persisted write or a planning/suggestion surface, not when a session simply runs out of time to look further.
---

# SEO God — the MetaDescription guard sweep terminates at round 6 (7 real write paths); a live-write-path vs. planning/suggestion-surface discriminator closes the search

## Core Claims

1. Task 1324 (PR #824) went 6 rounds on the same "raw AI text reaches a live meta description"
   defect class: 7 independently-discovered write paths, each fixed with the identical one-line
   `MetaDescriptionGuard.EnsureWithinLimit(...) ?? ...` pattern (see
   `seo-god-seocontroller-implementsuggestions-unguarded-sixth-path-1324.md` and
   `seo-god-createdraftfrombrief-unguarded-seventh-path-1324.md` for rounds 4 and 5).
2. Round 6 (this entry) fixed the round-5 finding (`AIContentController.CreateDraftFromBrief`)
   and then ran a repo-wide fresh grep sweep (`MetaDescription\s*=[^=]` across all of `backend/`,
   not just `Services`/`API`) specifically looking for an 8th path, per round 5's own recommendation.
   Two new candidates surfaced that hadn't been flagged in any prior round:
   `ContentClusterService` (`PillarContent`/`SpokeContent.MetaDescription`, from a "generate a
   pillar+spoke content cluster plan" AI feature) and `SearchConsoleOptimizationService`
   (`SuggestedMetaDescription`, from a "suggest a better title/description to improve CTR for an
   underperforming query" AI feature).
3. Both were traced end-to-end and ruled OUT OF SCOPE: neither value is ever written to a
   `BlogPost`/`Page` entity or pushed to WordPress. `ContentClusterService`'s output only reaches
   a controller's JSON response, a CSV export, and a Markdown export (`ContentClusterController.cs`
   — a content-strategy planning tool the user reads, not something auto-published).
   `SearchConsoleOptimizationService`'s output only reaches `GoogleSearchConsoleController.cs`'s
   JSON response (`SuggestForQueryAsync` — a CTR-suggestion the user reviews) with no "apply"
   endpoint found anywhere in the controller layer that would write it to a page. This round
   closed with **no 8th path found** — the sweep terminated.

## Key Concepts

- **A "write path" for this defect class means the value reaches a persisted entity field or a
  live push (WordPress REST/plugin-proxy), not merely "an AI produced this string somewhere in
  the call graph."** Grepping `MetaDescription\s*=` alone over-collects: it also matches
  read-only projections (`new ClassifiablePage { MetaDescription = p.MetaDescription }`), values
  that are already guarded upstream and simply propagated (`post.MetaDescription =
  generated.MetaDescription` where `generated` came from an already-guarded generator), pipeline
  context assignments guarded at their one read site downstream, and revert/undo paths restoring
  a previously-guarded historical value (`page.MetaDescription = auditLog.OldValue`).
- **The discriminator that separates real gaps from noise:** trace every unguarded hit to its
  terminal consumer. If the terminal consumer is `_context.SaveChanges()` on a `BlogPost`/`Page`
  entity, or a WordPress push, it's a real gap. If the terminal consumer is a controller JSON
  response, CSV/Markdown export, or any other "show this string to a human who must take a
  separate action to apply it" surface, it's out of scope for this specific guard — the guard's
  job is to protect what gets *published*, not every string an AI ever produces.
- **A positive stopping condition beats an open-ended "one more round" loop.** Five straight
  rounds each finding one more path (correctly, per
  `review-parallel-implementation-path-ungated-869ebn59q.md`) risked reading as "this approach
  never terminates, consider it broken." It terminates as soon as a full sweep classifies every
  remaining hit and finds zero real gaps — which is now the case for this field in this repo.

## Architecture / Mechanism

Same verification method as round 5 (`\.MetaDescription\s*=[^=]` grep, expanded here to the
looser `MetaDescription\s*=[^=]` to also catch object-initializer syntax with no leading dot,
e.g. `MetaDescription = MetaDescriptionGuard.EnsureWithinLimit(...)," `), but the novel step this
round was classifying *every* hit (not just the guard-missing ones) into "real write" vs.
"planning/suggestion surface" by following each one to its actual terminal consumer via a
targeted grep on the containing service/controller, rather than stopping once the guard's
presence/absence was determined.

## Implications for Jengo

When a PARALLEL-IMPLEMENTATION-PATH-UNGATED sweep for field X returns candidate write sites,
don't just check "does this site call the guard" — also check "does this site's value ever reach
a persisted entity or an external push." A site that skips the guard AND never reaches a real
sink is not a finding; including it as one in a review comment would send the implementer chasing
a non-bug and could tempt an unnecessary defensive guard call on a pure read/display path. This
discriminator generalizes beyond `MetaDescription`: any "AI content field needs sanitization
before every write" sweep (title tags, OG descriptions, schema markup, alt text, etc.) should
apply the same two-step process — grep, then trace each hit to its terminal consumer — before
reporting a gap.

## Connections to Existing Knowledge

- `knowledge/seo-god-seocontroller-implementsuggestions-unguarded-sixth-path-1324.md` (round 4)
- `knowledge/seo-god-createdraftfrombrief-unguarded-seventh-path-1324.md` (round 5 — recommended
  this exact fresh-sweep step for round 6)
- `knowledge/review-parallel-implementation-path-ungated-869ebn59q.md` (origin of this check)
- `knowledge/seo-god-iwebsiteconnector-length-guard-wordpress-only-1175.md` (same repo, same
  check, task 1175)

## Actionable Takeaways

- If this field's guard sweep is ever re-run for a genuinely new caller (a future AI feature
  writing `MetaDescription`), classify it against this same real-write-vs-suggestion-surface
  discriminator before treating a missing guard call as a defect.
- The 7-path enumeration for this repo is now believed complete as of round 6. A future finding
  would mean either a brand-new caller was added after this date, or this classification missed
  a real sink — re-verify the terminal consumer directly (`_context.SaveChanges()` / WordPress
  push) rather than assuming completeness from this note alone.
