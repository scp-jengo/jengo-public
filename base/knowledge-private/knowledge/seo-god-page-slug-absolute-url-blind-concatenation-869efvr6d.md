---
title: Page.Slug can be an absolute URL for plugin-proxy-synced sites — grep every baseUrl+Slug concatenation, not just the one the bug report names
source: task 869efvr6d, PR #687 (seo-god), review session 2026-08-22
type: pattern
date_integrated: 2026-08-22
tags: [seo-god, url-construction, dual-shape-field, review-pattern, plugin-proxy-sync]
relevance_to_jengo: recurring review checklist item — a field with two possible shapes (relative vs already-absolute) silently produces wrong output wherever a caller assumes only one shape, with no exception/crash to surface it
---

# Page.Slug dual-shape field — blind baseUrl+Slug concatenation

## Core Claims
1. `seo-god`'s `Page.Slug` column holds a BARE RELATIVE SLUG for sites synced via the raw
   wp-json REST path (`WordPressService.MapToPage`), but holds a FULL ABSOLUTE PERMALINK for
   sites synced via the seo-god WordPress **plugin's proxy API**
   (`WordPressService.MapProxyPageToPage` sets `Slug = dto.Permalink ?? dto.Link`).
2. Any code that does `$"{baseUrl}/{page.Slug.TrimStart('/')}"` unconditionally produces a
   doubled-domain URL (`https://site.com/https://site.com/page/`) for every plugin-proxy-synced
   site — silently wrong data, never an exception, never a 500, never a failing existing test
   (existing tests only ever exercise the relative-slug shape).
3. `UrlsController.BuildPublicUrl` already had the correct fix for this duality
   (`Uri.TryCreate(candidate, UriKind.Absolute, out var absoluteUri)` check before
   concatenating) — it just was never applied anywhere else that touches `Page.Slug`.
4. Task 869efvr6d / PR #687 fixed exactly one consumer (`SitemapService.GenerateAsync`,
   discovered live on website 9 / a client project). A repo-wide grep for
   `page.Slug` / `p.Slug` combined with `baseUrl`/`websiteUrl`/`website.Url` found the
   IDENTICAL unguarded pattern in 7 more call sites across the codebase:
   `BlogPostGeneratorService.cs:337`, `ContentContextService.cs:257`,
   `BrokenLinkCrawlerService.cs:214`, `GscIngestionWorker.cs:163`,
   `CannibalizationService.cs:89`, `CoreWebVitalsController.cs:74`,
   `InternalLinksController.cs:81,140`.

## Key Relations
- Dual-shape field (X can be either A-shape or B-shape depending on how the record was
  created) → every consumer of X must handle both shapes, or B-shape records silently corrupt
  whatever X feeds into.
- This is a narrower, DB-column-specific instance of the review protocol's
  MODULAR-CHECKER-SHARED-FIELD-UNCONSUMED / SHARED-SNAPSHOT-REUSE-FOR-NEW-PURPOSE family: a
  value's real shape/contract silently drifted (a proxy sync path was added later that stores
  something different than the original sync path), and every OLD consumer written before that
  drift assumes the OLD shape.

## Implications for Jengo (review protocol)
When a review fix corrects ONE consumer of a dual-shape field by adding a type/shape check
(`Uri.TryCreate(..., UriKind.Absolute, ...)`, a `str.startswith('http')` guard, a
JSON-shape sniff), grep the WHOLE repo for every OTHER raw consumer of that same field before
treating the fix as complete for the underlying data-integrity problem — even when the task's
own scope is legitimately narrow (fixing the one reported endpoint). The other consumers are
out of THIS task's scope (don't block the merge on them — same proportionality as
ORTHOGONAL-DEFERRED-DECISION/MODULAR-CHECKER-SHARED-FIELD-UNCONSUMED), but they are real,
already-existing latent bugs worth a dedicated follow-up task, not just a comment aside,
because each affects a DIFFERENT feature's data quality (AI content-context prompts, GSC
ranking match, cannibalization detection, Core Web Vitals lookups, internal-link suggestions)
for every plugin-proxy-synced site, not just the one the bug report named.

## Connections to Existing Knowledge
- Same shape as [[stale-comment-claiming-shared-content-locates-missing-wiring]] and the
  review protocol's MODULAR-CHECKER-SHARED-FIELD-UNCONSUMED pattern (seo-god technical-SEO
  audit, task 869cf620x) — a correctness fix applied to one consumer of a shared value while
  siblings keep the old, now-wrong assumption.
- Filed as ClickUp follow-up task 869enk54y (a client project / SEO God board), not blocking
  869efvr6d's own merge.

## Update 2026-08-22 — follow-up landed (task 869enk54y, PR #688), grep found 2 MORE beyond the enumerated 7
Extracted the duplicated absolute-vs-relative check into one shared `PageUrlResolver.Resolve`
(`SEOGod.Core/Utilities`) and switched both original implementations
(`SitemapService.ResolvePageUrl`, `UrlsController.BuildPublicUrl`) plus all 7 named call sites
to it. The task's own "how to review" instructions said to re-grep for `Slug` near
URL-building code before calling it done — running that re-grep DURING implementation (not
waiting for a reviewer to do it) turned up 2 more occurrences the original repo-wide grep in
this doc's Core Claim #4 had missed entirely:
- `FaqProposalService.BuildPublicUrl` — a 3rd duplicate of the same already-correct logic
  (not buggy, just more duplication).
- `ServiceCatalogService.BuildPageUrl` (GapAnalysis/Core-30 gap-analysis feature, task 571) —
  this one WAS buggy, same blind-concatenation shape, silently corrupting page-classification
  URLs for every plugin-proxy-synced site's gap analysis too.

**Why the original grep missed these:** it searched for the literal pattern
`page.Slug`/`p.Slug` textually adjacent to `baseUrl`/`websiteUrl` on the SAME line. Both misses
have the slug/baseUrl concatenation hidden one level of indirection behind a small private
helper method (`BuildPageUrl(websiteUrl, slug) => $"{websiteUrl...}/{slug...}"`) — a
same-line textual grep finds direct concatenation call sites but not concatenation wrapped in
a differently-named local helper. **Refined checklist item:** when re-grepping for a
blind-concatenation bug class, search in two passes — once for the raw field name pattern,
and once for any LOCAL method whose entire body is a one-line `$"{a}/{b}"` string interpolation
taking two string-ish parameters — the second pass is what catches wrapped indirection the
first pass structurally cannot.

## Update 2026-08-22 (round 3, same PR #688) — a THIRD grep pass found 2 MORE, using a
DIFFERENT code shape entirely (Uri-combining, not string interpolation)
The round-2 fix (XPublisher.ResolveCanonicalUrl, commit c7a7a7a6) was itself correct and
addressed the exact gap round-1's review named. Reviewing that fix with a fresh, broader
re-grep (every file touching `.Slug`, not just files matching a `url`-shaped variable-name
regex) found two more live instances, neither caught by either prior round's grep:
- `SEOController.BuildFullUrl` (backend/SEOGod.API/Controllers/SEOController.cs:789) — the
  same `baseUrl + "/" + slug.TrimStart('/')` shape as the original 7, called from the
  SERP-preview endpoint with `slug = page.Slug`. Missed because prior re-greps searched for
  the pattern near a `url`-named variable close to `Slug` on adjacent lines/one-line-helper
  bodies — this one's parameter is literally named `slug`/`siteUrl`, which the regex should
  have caught, meaning **grep coverage itself, not just indirection depth, is fragile round
  to round** — always re-run a fresh full-repo sweep rather than trusting "no NEW matches vs
  last time" when patterns get refined between rounds.
- `BrandEntityAuditService.DiscoverCandidateUrlsAsync`
  (backend/SEOGod.Services/BrandEntity/BrandEntityAuditService.cs:199) — a GENUINELY NEW code
  shape: `Uri.TryCreate(homepageUri, "/" + slug.Trim('/'), out var resolved)`. This is
  `Uri`-relative-combining, not string interpolation — the string-interpolation-shaped grep
  pattern from round 2's checklist item cannot match it at all, since there's no `$"{a}/{b}"`
  anywhere in the line. Verified live with a throwaway console app: for slug =
  `"https://example.com/some-page"` this resolves to
  `https://example.com/https://example.com/some-page` — the identical doubled-domain
  corruption, produced by a completely different mechanism (an absolute-looking string fed as
  the *relative* half of `Uri.TryCreate(Uri baseUri, string relativeUri, out Uri result)`,
  which prefixes it with `/` and treats it as a path segment rather than recognizing it as
  already-absolute).

**Refined checklist item (v2):** a re-grep for this bug class needs at least THREE passes, not
two — (1) raw field name adjacent to a URL-ish variable, (2) any local helper whose body is a
one-line string interpolation, and (3) any `Uri.TryCreate(someBaseUri, <slug-derived-string>,
...)` call — the 2-argument relative-combining overload silently reproduces the exact same
corruption class as string concatenation, and looks nothing like it in source. More generally:
**a same-shape grep pattern that worked for the previous round's gaps is not proof the next
round has none** — every round in this task's history (1, 2, 3) found a gap using a subtly
different code shape than the round before it. Treat "the re-grep passed" as a weak signal on
a field known to have this dual-shape hazard, not a completion proof — the strongest available
check is still enumerating every consumer of the tainted field (`Page.Slug`/`BlogPost.Slug`)
directly, one by one, rather than trusting any single grep pattern to be exhaustive.
