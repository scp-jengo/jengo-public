---
title: "WordPress core silently injects a 'Sitemap: .../wp-sitemap.xml' robots.txt line via a priority-0 filter with no visible source in any plugin/theme code — and it can 404 even while WP core believes sitemaps are 'enabled'"
source: "JengoWork task 982, example.com (seo-god WordPress plugin), 2026-08-30"
type: "discovery"
date_integrated: "2026-08-30"
tags: ["wordpress", "seo-god", "sitemap", "robots.txt", "wp-core-internals", "example.com", "ftp-diagnosis"]
relevance_to_jengo: "Any future robots.txt/sitemap task on a WordPress client site should check this mechanism before assuming a plugin or theme is the source of an unexplained robots.txt line."
---

# WordPress core's native sitemap robots.txt line has no grep-able source in userland code

## Core Claims

1. WordPress core (5.5+) registers its own `Sitemap: <site>/wp-sitemap.xml` line in `robots.txt`
   via `WP_Sitemaps::add_robots()` (`wp-includes/sitemaps/class-wp-sitemaps.php`), hooked as
   `add_filter('robots_txt', array($this, 'add_robots'), 0, 2)` — **priority 0**, registered only
   from inside `WP_Sitemaps::init()`, itself only called via `wp_sitemaps_get_server()` on the
   `init` action (default priority 10). None of this appears in any plugin or theme's own PHP —
   grepping a client site's active plugins/theme for `"wp-sitemap"` or `"Sitemap:"` can come back
   completely empty even though the line is present and dynamically generated on every request.
2. The registration is gated on `sitemaps_enabled()`, which itself is `get_option('blog_public')`
   filtered through `apply_filters('wp_sitemaps_enabled', $is_enabled)`. This is the ONE
   WordPress-blessed override point: `add_filter('wp_sitemaps_enabled', '__return_false')` (or a
   conditional callback) is the correct way to turn off both the native `/wp-sitemap.xml` endpoint
   AND the robots.txt line it injects — not a hand-rolled `robots_txt` filter that tries to strip
   the line back out after the fact (fragile string-matching, and doesn't stop the endpoint itself
   from existing).
3. **The robots.txt line can be advertised even when the native `/wp-sitemap.xml` endpoint 404s.**
   `sitemaps_enabled()` (gate for BOTH the robots.txt line and functional rewrite registration) can
   evaluate true while the endpoint itself still fails to resolve for unrelated reasons — WordPress
   core's own filter docblock explicitly documents this asymmetry ("When XML Sitemaps are disabled
   via this filter, rewrite rules are still in place to ensure a 404 is returned") — meaning
   "the robots.txt line exists" is NOT proof "the sitemap actually works," and the 404 itself gives
   no clue as to why (it renders as a normal theme 404 page, indistinguishable from a genuinely
   missing page).
4. This is diagnosable with zero code-repo access — WP core files are plain PHP, servable via any
   working FTP credential the same as theme/plugin files: `RETR
   wp-includes/sitemaps/class-wp-sitemaps.php` off the live server directly answers "who adds this
   line and under what condition" faster than guessing from symptom + plugin list alone.
5. Applied here (task 982, example.com): AIOSEO was already confirmed inactive on this site
   (see `ownernl-aioseo-removed-seo-god-plugin-key-required-901.md`), so there was no
   obvious plugin culprit for the dead `wp-sitemap.xml` robots.txt line — the actual source was WP
   core itself. Fix shipped in the `seo-god` WordPress plugin: `SEO_God_Sync::maybe_disable_native_sitemap()`
   hooked to `wp_sitemaps_enabled`, returning `false` once the plugin's own sitemap
   (`seo_god_website_id` + `seo_god_base_url`) is configured for the site — so robots.txt only ever
   advertises the sitemap that actually works, and every SEO God client site benefits, not just
   this one.

## Key Concepts

- **`robots_txt` filter priority matters and core claims priority 0** — any plugin adding its own
  `Sitemap:` line at the default priority 10 will always render AFTER WordPress core's native line
  in the final `$output` string, which is a useful ordering signal when reverse-engineering an
  unexplained robots.txt line's origin (core's own line, if present, is always first among filtered
  additions — though still after the base `User-agent: */Disallow/Allow` block, which core builds
  BEFORE calling `apply_filters('robots_txt', ...)` at all).
- **`wp_sitemaps_enabled` vs. stripping the `robots_txt` filter output** — the former is the single
  gate that controls both the endpoint's real behavior and the robots.txt advertisement together;
  post-hoc string manipulation of `$output` only fixes the symptom (the line) while leaving the
  underlying endpoint's rewrite rules/behavior unchanged.

## Architecture / Mechanism

`do_robots()` (`wp-includes/functions.php`) fires `do_action('do_robotstxt')` FIRST (nothing from
`WP_Sitemaps` is hooked there), THEN builds `$output = "User-agent: *\n..."`, THEN calls
`apply_filters('robots_txt', $output, $public)` once and echoes the result. `WP_Sitemaps::init()`
(triggered by `add_action('init', 'wp_sitemaps_get_server')`, default priority 10) registers
`add_robots()` on that `robots_txt` filter at priority 0 — but only if `sitemaps_enabled()` is true.
`add_robots()` itself only checks `$is_public`, not whether the sitemap it's about to reference
actually resolves.

## Implications for Jengo

- Before concluding "no plugin/theme code is adding this robots.txt/meta/header line" on any
  WordPress client site task, remember userland code is not the only possible source — WP core
  itself injects several things (sitemaps, RSD link, oEmbed discovery, etc.) via filters/actions
  that never appear in a repo-wide grep of installed plugins.
- Live FTP access to a WordPress site includes full read access to `wp-includes/`/`wp-admin/` core
  files, not just the theme/plugin directories a task's own repo maps to — use it to ground-truth a
  mechanism directly rather than guessing from symptoms plus a plugin list.
- When disabling a native WP feature that also drives a robots.txt/sitemap.xml/similar
  crawler-facing signal, prefer the feature's own documented enable/disable filter
  (`wp_sitemaps_enabled` here) over stripping output after the fact — it's both more correct and
  usually one line.

## Connections to Existing Knowledge

- `ownernl-aioseo-removed-seo-god-plugin-key-required-901.md` — established AIOSEO was
  already inactive on this site before this task started, which is what made "who's adding this
  line" a genuine mystery rather than an obvious AIOSEO leftover.
- `seo-god-github-cli-tokens-revoked-pr-creation-blocked.md` — a GitHub token from the vault was used to open/merge this task's PR.

## Actionable Takeaways

- On any future "unexplained robots.txt/sitemap/meta line" WordPress task with no obvious plugin
  source: fetch the relevant WP core file directly over FTP before spending more time grepping
  plugin/theme code that was never going to contain the answer.
- When a "disable this WP feature" fix is needed, look for the feature's own `_enabled`-style
  filter first — it's usually the single correct switch, cleaner than filtering the feature's
  downstream output.
