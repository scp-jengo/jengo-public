---
title: FlexTypesController.GetAll never filters by IsVisibleOnWebsite — task "how to test" instructions citing it are unreliable
source: task 3054 review (a client Insights, PR #1371), 2026-09-09
type: discovery
date_integrated: 2026-09-09
tags: [a client-platform, flex-types, isvisibleonwebsite, wordpress-sync, review-verification]
relevance_to_jengo: prevents a false CHANGES REQUESTED on any future a client-platform task whose own "how to test" cites the raw types list to confirm a hidden/duplicate Type no longer appears
---

# FlexTypesController.GetAll ignores IsVisibleOnWebsite

## Core Claims

1. `FlexTypesController.GetAll` (the types list endpoint; a visibility filter exists only on the unrelated era-count endpoint) queries `_db.FlexTypes` with **no visibility filter at all** — every Type row is returned regardless of `IsVisibleOnWebsite`.
2. `IsVisibleOnWebsite` only takes effect through `FlexTypesController.Update`: when the flag changes, it fires `_wpVisibility.PushTypeVisibilityAsync(id)`, which pushes the visibility state to WordPress. That WP-side push (unpublish/redirect/sitemap exclusion) is where hiding actually becomes observable — never the raw registry `GetAll` list.
3. Consequence: a task whose own "How to test" instructions say something like "the types list returns one X" to prove a duplicate/hidden Type no longer shows is testing the wrong layer. That call will ALWAYS include the hidden duplicate. The real acceptance check is the live WordPress site (old URL 301-redirects to the canonical page, sitemap has one entry, category archive pages don't list it).

## Implications for Jengo

- When reviewing (or refining) a a client-platform task that hides a Type via `IsVisibleOnWebsite=false` and the task's own test instructions cite the raw types list (or `GetById`, which also never exposes `isVisibleOnWebsite` in its DTO), don't treat a "both duplicates still appear in that JSON" result as a defect — verify against the live WP site instead (old URL redirect, sitemap, category archive pages) before concluding anything is broken.
- When refining a similar future task, correct the "how to test" line to point at the live site rather than the raw list endpoint, so the next implementer/reviewer doesn't waste a cycle on a false negative.

## Connections to Existing Knowledge

- Sibling of `a client-insights-type-fallback-content-not-persisted-name-keyed-3054.md` (same task/PR: `ApplyTypeFallbackContent` injects rich Type content at GET-time only, keyed on an exact name match, never persisted) — both are FlexTypesController quirks that make its GET-side behavior diverge from what a task's prose assumes.
- Related pattern class: `a client-migrationcontroller-allowlist-wiring-gap-869et5hzr.md` (a 404 on an admin controller doesn't mean "not deployed", check the allow-list) — same theme of "the API's raw response doesn't mean what the task text assumes it means; trace the actual code path."

## Actionable Takeaways

- For any Type/Category visibility-hide task on a client-platform, verify via: (1) the Change-proposal / PUT confirms `IsVisibleOnWebsite=false` was set (can't read it back — write-only field, confirm via the `visibilityChanged` WP-push side effect instead), (2) old URL 301-redirects to the canonical page, (3) sitemap XML lists only one entry, (4) both category archive pages render correctly by curl/grep. Never rely on the raw list or get-by-id endpoints to prove something is hidden.
