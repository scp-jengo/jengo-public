---
title: SEO God's SEO_God_Per_Page_SEO singleton was only instantiated inside is_admin(), silently disabling its own front-end filters
source: task 2982 (SEO God WordPress plugin, example.com html-lang fix)
type: discovery
date_integrated: 2026-09-09
tags: [seo-god, wordpress, wp-hooks, is_admin, latent-bug, filter-registration]
relevance_to_jengo: recurring class of bug across every WP plugin in this ecosystem — a class whose constructor registers BOTH admin-only hooks (meta boxes) and front-end filters (meta tag overrides) can silently lose the front-end half if its instantiation is gated behind is_admin() for the wrong reason
---

# SEO God: is_admin()-gated singleton silently disabled its own front-end filters

## Core Claims

1. `add_filter()`/`add_action()` registrations only take effect if the object whose method
   is being hooked actually gets constructed on that request. A singleton with a lazy
   `get_instance()` never runs its constructor — and never registers its hooks — unless
   something calls `get_instance()` during that specific request.
2. `seo-god.php`'s `init()` called `SEO_God_Per_Page_SEO::get_instance()` ONLY inside
   `if (is_admin())`, alongside genuinely admin-only classes (`SEO_God_Admin`,
   `SEO_God_FAQ_Meta_Box`). But `SEO_God_Per_Page_SEO`'s constructor ALSO registers
   `seo_god_meta_title`/`seo_god_meta_description` filters — consumed by
   `SEO_God_Meta_Tags` on the PUBLIC front-end (`pre_get_document_title`, OG/Twitter tags).
3. Net effect: per-page meta title/description overrides (an existing, apparently-working
   feature, exercised by its own passing test suite) never actually applied on any real
   front-end page load — only inside wp-admin, where `apply_filters('seo_god_meta_title', ...)`
   is never even called by the code that renders the public page.
4. This went undetected because the standalone test suite (`test-per-language-seo.php`)
   calls `SEO_God_Per_Page_SEO::get_instance()` directly, bypassing `seo-god.php`'s `init()`
   entirely — so the tests exercise the filter logic correctly while never exercising
   whether the object gets instantiated on a real request at all. **Green tests do not
   prove a hook fires in production if the test harness sidesteps the real bootstrap path.**

## Key Concepts

- **Instantiation gating vs. hook gating**: `is_admin()` is a legitimate way to skip
  registering hooks whose triggering ACTION only ever fires in wp-admin (`add_meta_boxes`,
  `admin_enqueue_scripts`, `save_post` for classic meta-box submission). It is NOT a safe
  way to gate a class whose constructor ALSO registers hooks that fire on the front-end —
  every hook in that constructor shares the same fate as the class's instantiation point.
- **Silent failure mode**: there is no error, no warning, no log line. The filter tag simply
  has zero registered callbacks on that request, so `apply_filters($tag, $default, ...)`
  returns `$default` unchanged — indistinguishable from "no override was ever set."

## Implications for Jengo

- When adding a NEW front-end-consumed filter to an EXISTING class, always check where that
  class is instantiated, not just where the filter is registered. A `grep "ClassName::get_instance"` across the plugin bootstrap file, checked against whether ANY match sits inside an `is_admin()`/`wp_doing_ajax()`/`wp_doing_cron()` conditional, is a 30-second check that catches this
  whole bug class before shipping.
- When a class's constructor mixes admin-only hooks (meta boxes, admin_enqueue_scripts) with
  front-end filters (content overrides), the SAFEST fix is to instantiate it unconditionally
  — the admin-only hooks are harmless to register outside wp-admin since their triggering
  actions simply never fire there. Splitting the class in two (admin concerns vs. front-end
  filter concerns) is the "correct" long-term fix but is unnecessary churn for a one-line
  instantiation-site move.
- A standalone PHPUnit-free test that calls `get_instance()` directly (bypassing the real
  plugin bootstrap `init()`) can mask this exact bug forever — it proves the filter CALLBACK
  is correct, never that the callback gets REGISTERED on a real request. Worth a periodic
  audit: does the plugin's own `init()` method instantiate every class whose constructor
  registers a filter that `class-meta-tags.php` (or another front-end-rendering class) calls
  via `apply_filters()`?

## Connections to Existing Knowledge

- Sibling of the general WP-hook-timing lesson: `language_attributes` fires while rendering
  `<html>`, structurally before `wp_head()` — a filter meant to run "next to" a `wp_head`-hooked
  function (per this same task's technical notes) needs its OWN `add_filter()` registration,
  it cannot literally live inside a `wp_head`-called method.
- Same "silent no-op filter registration" failure shape as
  `jengo-knowledge-private/knowledge/reviewer-suggested-fix-wrong-premise-live-regression-1090.md`
  (task 1090/PR#793) — that one was a WRONG GATING CONDITION on a real hook; this one is a
  hook that never gets registered AT ALL on the affected request type.

## Actionable Takeaways

- Fixed in PR #869 (`owner/seo-god`): moved `SEO_God_Per_Page_SEO::get_instance()`
  out of the `is_admin()` block into the unconditional optimizer-module section of `init()`.
  This also retroactively fixed the pre-existing (previously undetected) front-end
  meta-title/description override gap as a side effect, not just the new content-language
  filter this task added.
- When implementing ANY new task that adds a filter consumed by `class-meta-tags.php` (or
  similar), verify the owning class's instantiation site is unconditional BEFORE writing the
  filter itself — it's a 30-second check that prevents shipping a feature that silently never
  fires live.
