---
title: SEO God's audit-checker crawl caps at 25 pages (too small for full-site scans); the Redirect table exists but nothing pushes it live to WordPress
source: task 2986 (JengoWork board 5, SEO God), refinement session, 2026-09-09
type: pattern
date_integrated: 2026-09-09
tags: [seo-god, audit-checker, wordpress, redirect, architecture-limit]
relevance_to_jengo: two reusable gotchas for any future "scan the whole site" or "auto-fix via redirect" SEO God ticket — both would otherwise be discovered fresh via a full Explore pass each time.
---

# SEO God audit-checker crawl cap + Redirect table has no live-WordPress-push path

## Core Claims

1. `TechnicalAuditService`'s crawl (the `IAuditChecker` extension point documented in
   `seo-god-audit-checker-extension-point-770.md`) caps at `MaxAuditPages = 25` per site. That's
   fine for spot-checking SEO issues on a representative page sample, but wrong for any ticket
   whose Done-when needs to see EVERY page/post on a site (duplicate-slug detection, sitewide
   broken-link sweeps, etc.) — a real client site can have 50-90+ posts in a single duplicate-slug
   family alone (confirmed cross-site scan, task 2986: example.com had 26 families/56 pages).
   Default to the standalone-feature pattern (`BrokenLinkCrawlerService`,
   `backend/SEOGod.Services/Background/BrokenLinkCrawlerService.cs` — own entity, own controller,
   own Hangfire job, own frontend page) instead of `IAuditChecker` whenever a ticket needs
   complete site coverage, not a sample.
2. The genuine "page through every post via the live WordPress REST API" primitive already exists
   and should be reused rather than re-written: `WordPressService.FetchBlogPostsAsync`
   (`backend/SEOGod.Services/WordPress/WordPressService.cs:156-194`) loops `page`/`per_page=100`
   against `/wp-json/wp/v2/posts`, breaking when a page returns fewer than `per_page` results,
   capped at page 10 (~1000 posts).
3. `Redirect` (`backend/SEOGod.Core/Models/Redirect.cs`) + `RedirectController`
   (`backend/SEOGod.API/Controllers/RedirectController.cs`) give full CRUD + CSV import for
   redirect rows, and `Page.CanonicalUrl` exists as a DB column — but grepping `_context.Redirects`
   shows the controller is the ONLY consumer. There is no middleware or WordPress-push mechanism
   that makes a `Redirect` row actually take effect as a live 301 on the connected WordPress site.
   Any ticket that assumes "create a redirect" = "the live site now redirects" is wrong as of
   2026-09-09 — it only means a row exists in SEO God's own database.

## Implications for Jengo

- Before scoping ANY "scan/detect across the whole site" SEO God ticket, check whether 25 pages
  is enough coverage for the Done-when as written. If not, point the implementation at the
  standalone-feature pattern + `FetchBlogPostsAsync`, not `IAuditChecker`.
- Before scoping ANY "auto-fix via redirect" Done-when, do not assume the fix reaches the live
  WordPress site. Scope it to "creates a `Redirect` row in SEO God's database" unless the ticket
  is explicitly asking to build the (currently nonexistent) live-push mechanism, which is its own,
  separately-sized piece of infrastructure.

## Connections to Existing Knowledge

- [[seo-god-audit-checker-extension-point-770]] — the `IAuditChecker` pattern this doc explains
  the limit of.
- Sibling standalone-feature precedent for the same "own entity/controller/job/page" shape.

## Actionable Takeaway

Grep `backend/SEOGod.Services/Background/` for an existing standalone scanner before assuming a
new site-wide detection feature belongs in the audit-checker pipeline — the 25-page cap is a hard
architectural ceiling, not a config value to bump.
