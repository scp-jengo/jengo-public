---
title: a client project-wp-theme HowTo/Article schema injector reuses Yoast's own WebPage @graph node instead of re-deriving name/url/description/dates
source: JengoWork task 1431 (board 1, a client project)
type: pattern
date_integrated: 2026-09-04
tags: [a client project, wordpress, schema-org, yoast, json-ld, deploy-drift]
relevance_to_jengo: reusable technique for any future markup-driven schema injector on this site (or any Yoast-powered WP site) that needs page-level metadata (name/url/description/dates) - and a positive confirmation that task 1130's develop/live reconciliation is holding up, narrowing the previously-documented drift risk
---

# a client project-wp-theme: HowTo + Article injector reuses Yoast's own WebPage node

## Core Claims

1. `/how-to-authenticate-a-painting/` had genuine step-by-step content (7 numbered
   steps under a "Step-by-Step" H2) but only Yoast's default WebPage/BreadcrumbList/
   Organization/WebSite schema - no HowTo, and since it's a WP `page` post type (not
   `post`), not even Article/BlogPosting (Yoast only auto-adds Article typing for the
   `post` post type by default).
2. Rather than re-deriving `name`/`url`/`description`/`datePublished`/`dateModified`
   from individual `<meta>` tags (a canonical `<link>`, an `article:modified_time`
   meta, etc.), the new injector regex-extracts Yoast's own already-rendered
   `@graph` JSON-LD block from the buffer, `json_decode`s it, and pulls the `WebPage`
   node straight out: `$page['url']`, `$page['description']`, `$page['datePublished']`,
   `$page['dateModified']`, `$page['name']` (stripped of the trailing `" - {site
   name}"` suffix Yoast appends). This is strictly more reliable than meta-tag
   scraping because Yoast's own graph is the actual source of truth those meta tags
   are derived from, and it needed zero new regexes for canonical/description/dates.
3. The injector guards against duplicating an Article/BlogPosting node that might
   already exist (e.g. on a future `post`-type page matching the same heading
   pattern) by checking `strpos($buffer, '"@type":"Article"')` /
   `'"@type":"BlogPosting"'` before emitting its own Article block - HowTo still
   emits regardless, since that's never auto-added by Yoast for any post type.
4. Confirmed positive: fetching live `functions.php` via the WP admin Theme File
   Editor (per the established pre-write-check convention, see
   `a client project-live-functions-php-diverges-from-every-git-branch-1123.md`) showed
   live and `origin/develop` are now closely aligned for the FAQ/Review/Speakable
   injectors and the newer llms.txt/security.txt blocks (task 1130's reconciliation +
   subsequent same-day-shipped tasks are holding) - the only remaining live-only
   content was task 1438's not-yet-merged security.txt PR, expected since its PR was
   still open. This narrows (does not eliminate) the drift risk documented in 1123/1130.

## Architecture / Mechanism

Same `ob_start`/`template_redirect` buffer-injection technique as the existing
FAQPage/Review/Speakable injectors: regex the fully-rendered HTML buffer for a
"Step-by-Step: ..." `<h2>` section followed by "Step N: ..." `<h3>` headings, inject a
stable `id="art-howto-step-N"` onto each step heading (idempotent - skipped if an id
already exists), then build `HowTo`/`Article` JSON-LD and splice it before `</head>`.
New this time: `art_revisionist_howto_schema_page_node()` parses the buffer's own
first `@graph`-bearing `<script type="application/ld+json">` block and returns the
`WebPage` node, giving every other function in the file a ready-made pattern for
"I need this page's canonical url/title/description/dates inside a buffer callback"
without adding new WP-function calls or new regexes.

## Implications for Jengo

- Any future markup-driven schema injector on a Yoast-powered site that needs
  page-level metadata should reach for this "parse Yoast's own @graph node out of
  the buffer" pattern first, before writing bespoke meta-tag regexes or depending on
  WP query functions (`get_the_date()`, `is_singular()`, etc.) inside an `ob_start`
  callback whose execution timing relative to the WP query lifecycle is less certain.
- Live-deploy discipline for this repo (no CI/CD): fetch live `functions.php` via
  Theme Editor, diff/confirm it matches your pre-change baseline immediately before
  writing (closes the "did drift land between my fetch and my write" race), submit
  via `CodeMirror.setValue()`/`.save()`, then re-fetch the live PAGE (not just the
  file) to confirm the actual rendered JSON-LD is correct.

## Connections to Existing Knowledge

- `a client project-live-functions-php-diverges-from-every-git-branch-1123.md` - the
  drift this session's live-fetch re-confirmed is narrowing, not the first time this
  check has been run.
- `wp-admin-theme-editor-live-content-fix-bypasses-archived-repo-789.md` - the
  Playwright + CodeMirror deploy recipe reused verbatim here.

## Actionable Takeaways

- Reuse `art_revisionist_howto_schema_page_node()`'s pattern (or literally the same
  helper) for any future a client project-wp-theme schema-injector task needing page
  metadata.
- Task 1130's reconciliation work is holding up two tasks later (1423, 1438, now
  1431) - the "file a dedicated reconciliation task" approach from 1123/1130 worked;
  no need to re-flag the drift as urgent on future small schema tasks unless a fresh
  live-fetch shows it's regressed again.
