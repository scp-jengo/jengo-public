---
title: AI-classification review wizard wires "override" only to the unmatched bucket, never the matched-but-wrong bucket
source: JengoWork task 571 (SEO God, PR #664, GBP services vs website page gap analysis)
type: pattern
date_integrated: 2026-08-21
tags: [code-review, ai-classification, ux-completeness, seo-god, acceptance-criteria]
relevance_to_jengo: recurring review checklist item — any feature that has an AI/LLM classify-then-review step needs this specific check
---

# AI-classification review wizard: override control scoped to "no match" only, not "wrong match"

## Core Claims

1. When a feature's flow is "AI classifies X against a taxonomy, user reviews and corrects,"
   the review UI commonly implements TWO distinct buckets that need TWO distinct override
   paths: items with NO classification (needs an assignment) and items WITH a classification
   that might be WRONG (needs a re-assignment or clear). It is easy to build only the first
   path and believe the feature is complete, because the first path is what a developer
   naturally reaches for first ("here's the leftover stuff, let the user file it") — the
   second path requires deliberately adding a control to rows that already look "done."
2. The tell in code: a single override function/endpoint (e.g. `PUT mappings/{id}`) that IS
   correctly generic (works for any mapping row regardless of current state) — but the
   FRONTEND only wires a UI control to it for one bucket's rows. The backend is not the gap;
   the UI wiring is.
3. This directly fails any acceptance criterion phrased as "user overrides persist" or a User
   Flow step phrased as "review ... override where wrong" — both explicitly imply correcting
   an EXISTING (wrong) assignment, not just filling in a missing one.
4. Test suites for this shape of feature frequently only exercise the "assign the unmatched
   item" path (since that's the only wired control) — so "N/N tests pass" gives zero signal
   about the missing path; it isn't tested because it doesn't exist to test.

## Key Concepts

- **Two-bucket classification review:** unmatched (no assignment yet) vs matched-but-maybe-wrong
  (has an assignment, could still be incorrect). Both need a correction control.
- **Backend-generic, frontend-narrow gap:** the backend endpoint is fully correct and reusable;
  the gap is purely that the frontend never renders a second call site for it.

## Architecture / Mechanism

Concretely, in `GapAnalysisPage.tsx` (SEO God, task 571):
- The Gaps step's per-service table renders `svc.mappedUrl`, `svc.confidence` — read-only,
  no control — for any service where `svc.hasPage === true`.
- The SAME page's `unmatchedPages` table renders a `<select>` wired to `overrideMapping(p.mappingId, ...)`.
- `overrideMapping` POSTs to `PUT /api/websites/{id}/service-catalog/mappings/{mappingId}` —
  the exact same generic endpoint that would work fine for a matched row's `mappingId` too.
- The task's own Frontend Requirements named a distinct "page mapping review table" deliverable
  (a THIRD view, separate from "gap report view") that never got built at all — the "Map" wizard
  step was reduced to just a "Classify Pages" button + progress bar, skipping the review table
  entirely and jumping straight to the Gaps view.

## Implications for Jengo

When reviewing (or refining/implementing) any AI-classify-then-review feature — content
categorization, page-to-taxonomy mapping, ticket auto-triage, image tagging, anything shaped
"AI assigns a label, human confirms/corrects" — explicitly check BOTH buckets get a correction
control, not just the leftover/unmatched one. Grep the frontend for every render site of the
override function's call; a hit count of 1 when the feature conceptually has 2 correction
scenarios is the tell, exactly like the SHARED-SNAPSHOT-REUSE and PARALLEL-LOGIN-ENDPOINT
classes of finding already in the review checklist.

## Connections to Existing Knowledge

- Sibling pattern, different mechanism: [[a client-platform-scalar-snapshot-third-recurrence-datastatus]]
  (a whitelist/snapshot excludes a field from one consumer) — here it's a UI control excluded
  from one bucket, not a field excluded from a snapshot, but the root shape ("the generic
  mechanism is correct, one consumer/rendering of it is incomplete") is the same family.
- Also relates to the PATTERN-CONSISTENCY-VS-EXPLICIT-NEW-AC check already in the review
  protocol (`jengo-agi`'s `AgentCoordinator.cs` review prompt) — the AC explicitly named
  "override where wrong," and a plausible-looking, partially-correct implementation (the
  unmatched-only override) can pass casual review because it looks complete for the common
  case (freshly classified site, mostly unmatched pages) without covering the harder case
  (a wrongly classified page needs re-assignment).

## Actionable Takeaways

- Add this as a review-time grep habit for any classify+review feature: find the override
  function, count its render sites in the frontend, compare against the number of distinct
  "this item's classification state" buckets the gap/report view distinguishes (typically:
  correct/confident, missing, and — the one that's easy to skip — present-but-possibly-wrong).
- When implementing this shape of feature from scratch, build the override control against
  the SAME table row regardless of `hasPage`/`confidence` state — a single "change service"
  dropdown per row (defaulting to the current assignment, `""` for none) naturally covers
  both buckets in one control instead of two separate code paths.
