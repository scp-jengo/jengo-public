---
title: "WordPress core's legacy /sitemap.xml -> /wp-sitemap.xml redirect survives wp_sitemaps_enabled=false (task 1437, PR #842)"
source: "JengoWork task 1437 (board 1, SEO God), TODO implementation session, 2026-09-04"
type: "discovery"
date_integrated: "2026-09-04"
tags: [wordpress, seo-god, example.com, sitemap, wp-core-quirk, redirect_canonical]
relevance_to_jengo: "Extends the task-982 sitemap-disable knowledge with the gap it left open; generalizes to every SEO God client site (not just example.com) once its own sitemap is configured."
---

# WordPress core's legacy /sitemap.xml redirect keeps firing after wp_sitemaps_enabled is filtered false

## Core Claim

Task 982 (PR #767, `SEO_God_Sync::maybe_disable_native_sitemap()`) filters `wp_sitemaps_enabled` to
`false` once a site's own SEO God sitemap is configured, which correctly stops WordPress core
from (a) registering the `/wp-sitemap.xml` rewrite rule and (b) advertising it in robots.txt. Its
own doc comment even says wp-sitemap.xml "still 404s cleanly ... rather than silently
disappearing" — true, but incomplete: WordPress core ALSO registers a separate, **unconditional**
legacy-path redirect, `WP_Sitemaps::redirect_sitemapxml()`, hooked onto the `redirect_canonical`
filter. That hook is registered regardless of whether `wp_sitemaps_enabled` is true or false — the
filter only gates the rewrite-rule registration, not this compat redirect. Net effect: on every
SEO God client site whose own sitemap has taken over, `/sitemap.xml` keeps 301-ing straight into
the now-404ing `/wp-sitemap.xml`, even though robots.txt (the actual crawl-relevant signal) is
correctly fixed.

Confirmed live on example.com via curl:
- `/sitemap.xml` → 301 (`x-redirect-by: WordPress`) → `/wp-sitemap.xml`
- `/wp-sitemap.xml` → 404
- `/?sitemap=1` (the query-var form) → 301 → `/` (the `sitemap` query var itself is no longer
  registered as public once the feature is disabled, so `redirect_canonical()` strips it as
  unrecognized and redirects to home — a second, independent symptom of the same root cause)
- robots.txt's own `Sitemap:` line (fixed by task 982) still works fine, unaffected

## Fix (PR #842)

`SEO_God_Sync` now owns `/sitemap.xml` itself instead of leaving it to core: registers its own
`^sitemap\.xml$` rewrite rule (same pattern as `class-llms-txt.php` — rewrite rule + query var +
one-time flush guard for sites where the plugin is already active), and on `template_redirect`
301s straight to whichever sitemap is actually live: SEO God's own once configured, or the same
`/wp-sitemap.xml` core would have used otherwise (so an unconfigured site never ends up
advertising zero sitemap). Uses `wp_safe_redirect()`, not `wp_redirect()` (task 869efjugn) — the
SEO God API host is already whitelisted via `allowed_redirect_hosts`.

## Implications for Jengo

- Any future `wp_sitemaps_enabled`-style filter-to-disable-a-core-feature pattern should be
  checked for a SEPARATE, unconditionally-registered compat/legacy hook that the filter doesn't
  actually gate — WordPress core sometimes splits "is the feature active" from "should old URLs
  still redirect somewhere", and disabling the former doesn't disable the latter.
- This is a live regression from task 982's own otherwise-correct fix, undetected until now
  because task 982's own test coverage only asserted the robots.txt line and the (accepted, by
  design) `/wp-sitemap.xml` 404 — nobody tested the separate `/sitemap.xml` legacy path.

## Connections to Existing Knowledge

- `jengo-knowledge-private/knowledge/` task-982 doc (robots.txt dead-line fix) — this is the gap
  that fix left open, on the exact same underlying `wp_sitemaps_enabled` mechanism.
- `[[seo-god-github-cli-tokens-revoked-pr-creation-blocked]]` — unrelated gh-account gotcha, but
  same repo; confirmed the owner gh account is what this repo's PRs need.
