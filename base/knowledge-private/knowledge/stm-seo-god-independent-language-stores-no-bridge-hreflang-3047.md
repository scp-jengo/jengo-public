---
title: STM and seo-god maintain independent per-post language data with no bridge; STM's default-language fallback re-breaks hreflang after task #958's fix
source: JengoWork task 3047 (board 1), backlog refinement session, 2026-09-09
type: discovery
date_integrated: 2026-09-09
tags: [wordpress, simple-translation-manager, stm, seo-god, hreflang, i18n, example.com, plugin-integration-gap]
relevance_to_jengo: a third, independent hreflang defect on the same plugin/site, caused not by a bug in either plugin alone but by two plugins each doing correct per-post language detection through completely separate, unbridged data stores
---

# STM/seo-god independent language stores leave hreflang wrong for unregistered posts

## Core Claims

1. Task #958 (merged PR #38, see [[stm-hreflang-unconditional-alternate-emission-fake-signal-958]])
   fixed STM's `Hreflang::inject()` to only emit a non-default-language alternate when
   `has_translated_content()` confirms real content exists, via
   `PostEditor::get_post_language()` (`includes/class-post-editor.php`).
2. `get_post_language()` queries `wp_stm_post_associations` for an explicit per-post
   language row, and when no row exists, falls back to `Settings::get_default_language()`
   (the SITE default, usually English) — line ~475. This fallback is reasonable in
   isolation (no data = assume the site default) but is silently wrong for any Dutch
   post that was written normally through WordPress and never manually registered
   through STM's own editor UI.
3. Meanwhile, a COMPLETELY SEPARATE plugin (`owner/seo-god`) already solves
   the "what language is this post actually written in" problem generally, via
   `SEO_God_Content_Language_Scanner`'s heuristic detection, stored in post meta
   `_seo_god_content_language` and exposed through the filter
   `seo_god_content_language` (see [[seo-god-per-page-seo-admin-gated-instantiation-blocks-frontend-filters-2982]]
   for the front-end-registration fix that makes this filter reliably fire, PR #869).
4. The two plugins never talk to each other about this. STM's `Hreflang::inject()`
   unconditionally self-references whatever `get_post_language()` returns for the
   default-language branch, so an undetected-by-STM Dutch post (correctly detected as
   Dutch by seo-god) still emits `hreflang="en"` and `hreflang="x-default"` pointing at
   itself — the exact bug task 3047 reports, one layer past task #958's fix.

## Key Concepts

- **Two plugins independently solving the same sub-problem (per-post language
  detection) is not redundancy, it's a bridging gap.** STM needs "is there a real
  translation to link to"; seo-god needs "what language is this page for meta tag
  purposes." Both reduce to the same underlying fact (this post's actual content
  language) but neither reads the other's answer.
- STM's `class-seo-god-integration.php` bridge class already exists but is
  one-directional (STM -> seo-god) today; task 3047's proposed fix adds the reverse
  read (seo-god's detected language -> STM's `get_post_language()` fallback).

## Architecture / Mechanism

`Hreflang::inject()` (STM, `wp_head` priority 3) -> `has_translated_content()` ->
`PostEditor::get_post_language($post_id)` -> queries `wp_stm_post_associations` ->
falls back to `Settings::get_default_language()` on no row.

`SEO_God_Content_Language_Scanner` / manual meta-box override -> post meta
`_seo_god_content_language` -> filter `seo_god_content_language` -> consumed today
only by `SEO_God_Meta_Tags::filter_language_attributes()` (the `<html lang>` fix,
task #2982).

## Implications for Jengo

- On any future i18n/hreflang task for an STM-plugin site, check whether seo-god (or
  any other language-detection mechanism) is ALSO installed on that site before
  assuming STM's own association table is the only source of truth — a post can be
  correctly language-detected by one plugin and still invisible to another.
- This is the third hreflang-family bug found on the same `Hreflang::inject()`
  function across two tasks (958, 3047) plus a fourth adjacent one still open
  (`<html lang>` mismatch, closed by #2982) — worth a full audit pass of every
  language-dependent code path on this site rather than continuing to fix them
  one report at a time, if a fourth report surfaces.

## Connections to Existing Knowledge

- [[stm-hreflang-unconditional-alternate-emission-fake-signal-958]] — the direct
  predecessor fix this task's bug survives past.
- [[seo-god-per-page-seo-admin-gated-instantiation-blocks-frontend-filters-2982]] —
  confirms the `seo_god_content_language` filter this fix would read from is reliably
  registered on front-end requests as of PR #869 (merged same day as this refinement).

## Actionable Takeaways

- Task 3047 refined with a concrete fix path: extend `PostEditor::get_post_language()`
  to consult `apply_filters('seo_god_content_language', '', $post_id)` before falling
  back to the site default, reusing the existing (currently one-directional)
  `class-seo-god-integration.php` bridge. No implementation done this session —
  refinement only.
