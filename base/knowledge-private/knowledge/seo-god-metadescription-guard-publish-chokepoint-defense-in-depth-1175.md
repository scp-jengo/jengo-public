---
title: SEO God meta-description length guard - publish choke point gives defense-in-depth beyond the 4 named generation sites
source: task 1175, PR #819 review (round 2)
type: pattern
date_integrated: 2026-09-02
tags: [seo-god, code-review, defense-in-depth, false-positive-gap, wordpress-connector]
relevance_to_jengo: prevents a future reviewer on this codebase from flagging a false-positive "unguarded write path" and re-implementing a fix that already exists structurally
---

# SEO God meta-description length guard - publish choke point gives defense-in-depth

## Core Claims

1. PR #819 (task 1175) added `MetaDescriptionGuard.EnsureWithinLimit` at 4 generation-layer
   sites (BlogPostGeneratorService, ContentPipelineService, ContentDescriptionService,
   ProductContentService) plus 2 WordPress publish-layer sites inside `WordPressService`
   (`UpdateSeoMetaOnlyAsync`, the private `UpdateSeoMetaAsync`).
2. Every `IWebsiteConnector.UpdateMetadataAsync` call for a WordPress-connected page/post
   funnels through `WordPressConnector.UpdateMetadataAsync` -> `WordPressService.
   UpdateSeoMetaOnlyAsync`, which independently re-applies the guard right before the live
   HTTP push - regardless of whether the caller already trimmed the value.
3. This means the two WordPress publish methods act as a choke point: ANY code path that
   ends in a WordPress metadata push is protected, even if that path was never audited or
   named in the original bug report.

## Key Concepts

- **Generation-layer guard**: trims the AI-generated string right after the LLM response is
  parsed, before it's stored anywhere.
- **Publish-layer guard (choke point)**: trims again immediately before the value leaves the
  process over HTTP to WordPress. Redundant with the generation-layer guard for paths that
  have one, but the ONLY protection for paths that don't.

## Architecture / Mechanism

Confirmed live delegation chain (verified via `WordPressConnectorTests.cs:66,
UpdateMetadataAsync_DelegatesToUpdateSeoMetaOnlyAsync`, and by reading
`WordPressConnector.cs:74-75`):

```
IWebsiteConnector.UpdateMetadataAsync (interface)
  -> WordPressConnector.UpdateMetadataAsync
    -> WordPressService.UpdateSeoMetaOnlyAsync   <-- guard applied here (line ~687)
```

`WordPressService.UpdatePageAsync` also funnels into the guarded private `UpdateSeoMetaAsync`
(line ~1190) for its own SEO-meta half of a full page update.

During review I traced two candidate "unguarded write paths" that looked identical in shape
to the bug this PR fixes (an AI-generated `MetaDescription` written straight to a field with
no guard call visible at the write site):

1. `PageAdvisorService.ApplyRecommendationAsync` (`SetPageFieldValue` sets
   `page.MetaDescription = value` from a raw LLM `auto_fix.new_value` JSON field - the
   generation prompt literally says "MetaDescription - SEO meta description, 150-160 chars"
   and trusts the LLM, the EXACT same anti-pattern task 1175 exists to fix). Reachable live
   via `POST recommendation/{id}/apply`, `POST recommendations/apply-batch`, and a one-click
   site-wide `POST website/{id}/batch-apply`.
2. `SEOController.cs:382` (`page.MetaDescription = analysis.SuggestedMetaDescription`, an
   AI-suggested value applied via a "Apply suggestion" action).

Both looked like real gaps on first read. Neither is: (1) is gated on `page.WordPressId`
being set (WordPress-only) and calls `_websiteConnector.UpdateMetadataAsync(...)` before
returning; (2) calls `_wordPressService.UpdatePageAsync(...)`. Both resolve through the
guarded choke point above, so the value that actually reaches a live WordPress page is
trimmed even though the in-process DB field briefly holds the untrimmed value.

Shopify/Medusa do NOT have this choke point - `ShopifyService.UpdateMetadataAsync` and
`MedusaService.UpdateMetadataAsync` push straight to their platform APIs with no guard call
anywhere in that class. Their only real caller is `ProductContentService` (confirmed by
grepping `IWebsiteConnector.UpdateMetadataAsync`/`IShopifyService`/`IMedusaService` callers
repo-wide), which IS guarded at the generation layer as of this PR's round 2 fix - so the
Shopify/Medusa product path is closed even without a matching connector-level guard.

## Implications for Jengo

When reviewing a future PR/task on this exact bug shape (an AI-generated field written
without a length/format guard) in SEO God:
1. Before flagging a new write site as a gap, trace whether it eventually calls
   `IWebsiteConnector.UpdateMetadataAsync` for a WordPress-connected entity - if so, check
   `WordPressService.UpdateSeoMetaOnlyAsync`/`UpdateSeoMetaAsync` first; the choke point may
   already cover it.
2. This does NOT generalize to Shopify/Medusa - those connectors have no equivalent
   choke-point guard, so any NEW caller of their `UpdateMetadataAsync` (beyond
   `ProductContentService`) would be a genuine gap requiring its own fix, same as round 1's
   original finding.
3. A local DB field can legitimately hold an untrimmed value even after this PR (e.g.
   `Page.MetaDescription` after a `PageAdvisorService` auto-apply) while the live published
   page is still correctly trimmed - this is a display/consistency nit, not an acceptance-
   criteria violation, since task 1175's stated bug is about what reaches a live page.

## Connections to Existing Knowledge

- Sibling pattern to `SIBLING-SAVE-PATH-SHARES-UNFIXED-BUG` and
  `PARALLEL-IMPLEMENTATION-PATH-UNGATED` review checks (both assume a gap is real once a
  second write site is found) - this is the inverse case: a second write site that LOOKS
  unguarded but isn't, because of an indirection layer neither check's heuristic accounts
  for (delegation through a shared connector method).

## Actionable Takeaways

- Before spending review budget on a "did we miss a write path" chase in this codebase,
  grep for `_websiteConnector.UpdateMetadataAsync` / `IWebsiteConnector` callers first and
  check whether the candidate path is WordPress-scoped (uses `page.WordPressId`) - if so,
  the choke point likely already covers it, and the investigation should confirm that via
  the delegation chain rather than assume a gap from the write-site read alone.
