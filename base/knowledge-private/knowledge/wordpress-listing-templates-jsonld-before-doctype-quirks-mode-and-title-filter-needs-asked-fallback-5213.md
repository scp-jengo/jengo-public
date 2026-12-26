---
title: jengo-listings SSR templates - JSON-LD echoed before get_header() puts the page in quirks mode, and a pre_get_document_title-only title is empty on classic themes
source: JengoWork task 5213 (board 89, Jengo Listings), review of <github-org>/jengo-listings PR #7, 2026-10-12
type: pattern
date_integrated: 2026-10-12
tags: [wordpress, seo, json-ld, quirks-mode, document-title, pre_get_document_title, theme, jengo-listings, review]
relevance_to_jengo: Any WP plugin template that prints head material before get_header() or that moves the title onto core filters; also the a client project-2026 theme fact.
---

# Two defects that 88 stubbed PHP checks and a first real-WordPress run did not show

PR #7 completed the SSR templates (JobPosting / FAQPage / ItemList JSON-LD). Both defects below were found by
reviewing on a real WordPress with a theme shaped like the live one, not by the stub tests.

## 1. A `<script>` echoed before `get_header()` is in front of the DOCTYPE -> quirks mode

`Jengo_Listings_SEO::inject_*` did `echo '<script type="application/ld+json">...'` and the templates call
`inject_*` before `get_header()`. The theme prints `<!DOCTYPE html>` inside `get_header()`, so the response started
with a `<script>`. HTML parsing then treats the document as having no DOCTYPE: `document.compatMode === "BackCompat"`
(Playwright: `page.evaluate("document.compatMode")`). Googlebot still reads the block, so nothing looks wrong in a
curl or a structured-data check, but every vacancy page rendered in quirks mode. The old code had the same echo (not
introduced by the PR); the course/directory templates still do it for `inject_item_list` / `inject_faq_page`.

- Detect: `curl -s URL | head -c 80` must start with `<!DOCTYPE`; or compatMode in a real browser.
- Fix: queue the block (`add_action('wp_head', fn() => print $html, 2)`) instead of echoing; every template that calls
  `inject_*` also calls `wp_head()`. Moving from quirks to standards mode changed nothing visible in the listing layout
  (full-page screenshots before/after: same content, only the theme header text shifted ~40px).
- The stub test `get_header()` printed `<html><head>` itself and so modelled the same wrong order; the regression test
  now asserts `strpos($html, '<html>') === 0`.

## 2. Title only through `pre_get_document_title` / `wp_title` = no title on a classic theme without title-tag support

The PR (to stop the "three titles" on a block theme) removed the plugin's own `<title>`. Core prints a title only when
something calls `wp_get_document_title()`: `_wp_render_title_tag` (needs `add_theme_support('title-tag')`), the block
template canvas, or the theme-compat header. `test.a client project.com` runs the classic theme `a client project-2026`; its
live `/vacancies/` head shows exactly ONE `<title>`, printed right after `<meta name="generator">` by the old plugin
echo, so the theme asks for none. Reproduced locally with a 5-file classic theme (header.php calling `wp_head()`, empty
functions.php): zero `<title>` on detail, combo and list.

- Fix that keeps the no-duplicate goal: the filter callback sets a `$title_asked` flag (by reference); a late
  `wp_head` (priority 99) action prints `<title>` only when the flag is still false. Block themes and title-tag themes
  ask, so they get no extra one; block theme + `get_header()` still shows two identical titles (theme-compat header +
  core), which is the theme's doing, same as before.
- Detect on a live site before trusting "the theme prints it": count `<title` in the old live head and look at where it
  sits relative to `<meta name="generator">` (the plugin's wp_head priority 10 echo comes after the generator tag).

## Reuse
- Review recipe for WP SSR plugins: (a) `head -c 80` of every rendered page, (b) compatMode in Chromium, (c) a second
  scratch theme without title-tag support, (d) count `<title`. Sandbox: copy a prior scratch site
  (`C:\temp\wp5213\site`, SQLite) to an own dir, change WP_HOME/WP_SITEURL ports, `php -S`; run the FastAPI service from
  `C:\Python312` uvicorn with `PYTHONPATH=<venv>\Lib\site-packages` when the venv lacks uvicorn.
- Related: [[wp-hook-order-first-sighting-baseline-and-ranker-coupling-found-on-real-wp-5340]] (stub tests agree, real
  WordPress disagrees).
