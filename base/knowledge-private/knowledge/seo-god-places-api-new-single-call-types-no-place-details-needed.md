---
title: SEO God GBP Category Audit — Places API (New) needs only Text Search, no Place Details; vault's Google key lacks Places API
source: Task 572 (JengoWork board 5, SEO God), 2026-08-21
type: discovery
date_integrated: 2026-08-21
tags: [seo-god, google-places-api, external-api-integration, vault-blocker, verification-technique]
relevance_to_jengo: reusable pattern for wrapping paid third-party APIs, and a concrete project-specific credential gap that will resurface on the task's own named follow-up
---

# GBP Category Audit (task 572) — Places API integration notes

## Core Claims

1. Google Places API (New) `POST places:searchText` already returns each place's full `types`
   array (not just `primaryType`) when the request's field mask includes `places.types` —
   a category-aggregation feature does NOT need a separate Place Details call per place, even
   though that's the naive reading of "Text Search + Place Details" in a task description.
2. `types` values are stable, English, snake_case identifiers (e.g. `heating_contractor`), not
   localized display strings — so a category audit is immune to "non-English category names"
   by construction if it aggregates over `types` rather than a localized `displayName`/
   `primaryTypeDisplayName` field.
3. The only Google API key in this project's vault (SEO God Google PageSpeed API Key, vault entry) does NOT have Places API (New) enabled on its GCP project —
   confirmed live: `PERMISSION_DENIED` / `SERVICE_DISABLED`.
4. When a task's "run it against real data" acceptance criterion is blocked by a missing/
   disabled external credential, the FAILURE path can usually still be verified live even
   though the SUCCESS path can't — don't let that stop you from shipping full error-handling
   coverage, and don't skip live verification of what IS reachable just because the happy
   path isn't.

## Key Concepts

- **Places API (New) vs legacy Places API** — two distinct Google Cloud API products with
  separate per-project enable/disable toggles and separate endpoints
  (`places.googleapis.com/v1/places:searchText` vs `maps.googleapis.com/maps/api/place/*`).
  A key can be valid for one Google product (PageSpeed Insights) and rejected outright for
  another (Places) on the exact same GCP project — this is normal, not a misconfiguration to
  "fix" by retrying.
- **Field mask–gated responses** — Places API (New) returns almost nothing by default; the
  caller must list every field it wants via the `X-Goog-FieldMask` header
  (`places.id,places.displayName,places.types,places.primaryType` for this use case). Omitting
  `places.types` silently returns places with no category data at all — no error.

## Architecture / Mechanism

`PlacesService` (SEOGod.Services/Gbp) wraps a single Text Search call:
1. `textQuery = "{serviceKeyword} in {city}"`, `maxResultCount: 20` (New API's per-call cap).
2. Aggregate `types[]` across all returned places into a count-per-category dictionary,
   excluding a small blocklist of generic container types (`point_of_interest`,
   `establishment`, `store`, etc.) that appear on almost every business and would otherwise
   dominate every ranked table.
3. Humanize each raw type (`heating_contractor` → `Heating Contractor`) for display.
4. Never throw for expected failure modes — return a result object with
   `Success/ErrorMessage/IsRetryable` so the caller can map cleanly to HTTP status codes
   (503 for invalid/disabled key, 429 for quota, etc.) instead of a raw exception.

## Implications for Jengo

- Before implementing any task whose "Technical Requirements" names a specific sequence of
  external API calls (e.g. "Text Search + Place Details"), check the API's current docs for
  whether one call's response can already satisfy the full requirement via field-mask/
  parameter tuning — the task author may not have known the API's response shape in detail.
  Note the deviation and rationale explicitly in the PR body so a reviewer isn't confused by
  the mismatch with the task's literal wording.
- This project's vault Google key is PageSpeed-only. Any future SEO God task needing Places
  API, Maps JavaScript API, Geocoding API, or any other distinct Google Cloud product should
  assume it needs its OWN enablement/key check first, not reuse this key blindly.
- **Follow-up consumer named in task 572 itself** — "GBP services vs website page gap analysis
  (Core 30)" — will hit the exact same Places-API-disabled blocker the moment it also needs
  live Places data. Check whether task 572's Google Cloud project has been fixed before
  assuming that follow-up can run its own live verification.

## Connections to Existing Knowledge

- Mirrors the general external-dependency-blocker routing pattern already documented for
  review sessions (`review-merged-code-external-dependency-blocker-routes-to-blocked.md`) —
  same principle applied at implementation time instead of review time: ship the code, verify
  what's verifiable, name the blocker plainly instead of silently skipping verification.
- Sibling pattern to the various "headless verification without a browser" entries in
  `jengo-system-private/CLAUDE.md` — this is the equivalent technique for "headless
  verification without a WORKING external API credential": verify the reachable failure path
  live through the real production code (a temporary, uncommitted test calling the real
  service class against the real disabled key), rather than settling for mocked-only coverage.

## Actionable Takeaways

- When wrapping a third-party API and only the error path is live-testable, write the mocked
  unit tests as normal, but ALSO add a temporary (not committed) test that exercises the real
  service class against the real, known-broken credential — this proves the parsing/mapping
  logic against an ACTUAL API response shape, not just a hand-authored fixture that might not
  match reality. Delete the temp file before the final commit; cite the live verification in
  the PR body and commit message instead.
- Vault key gaps like this one are worth flagging in the PR/ClickUp comment even when the rest
  of the task ships cleanly — `needs input`/blocked framing is for when NOTHING can proceed;
  here the right call was to ship the full feature and flag the one remaining live-data gap,
  matching the "split ticket" precedent in `CLAUDE.md`'s Human-Only-Actionable Tasks section.
