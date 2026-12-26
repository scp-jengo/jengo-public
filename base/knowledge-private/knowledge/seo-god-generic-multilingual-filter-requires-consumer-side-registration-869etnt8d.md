---
title: A generic "register your own multilingual plugin" filter can silently no-op forever if the consuming site's theme never registers it
source: task 869etnt8d (a client Insights, 2026-09-01) — SEO God FAQ block visibility/translation/RTL fix
type: pattern
date_integrated: 2026-09-01
tags: [seo-god, a client-platform, wordpress, i18n, multilingual, filter-extension-point, cross-repo]
relevance_to_jengo: recurring shared-plugin-across-many-sites architecture (SEO God) where a per-site integration gap is invisible from inside the plugin itself
---

# A generic multilingual-provider filter can silently no-op forever if nobody registers the concrete provider

## Core Claims

1. `seo-god/wordpress-plugin/seo-god/includes/sync/class-multilingual-helper.php` has native
   detection for WPML/Polylang/TranslatePress/Weglot/MultilingualPress, and exposes three
   generic filters (`seo_god_detect_multilingual`, `seo_god_current_language`,
   `seo_god_active_languages`) specifically so any OTHER multilingual plugin can register
   itself. This is documented in the file's own top-of-file comment, referencing "Simple
   Translation Manager's STM\SeoGodIntegration for a reference implementation" — a reference
   that does not exist anywhere in either repo (STM's own source isn't in either checkout; it's
   a separately-deployed WP plugin).
2. Registration is opt-in and lives entirely on the CONSUMING SITE's side (the theme's
   `functions.php`), not inside the seo-god plugin. `apply_filters()` on a filter tag with zero
   registered callbacks just returns its own default (`'none'`, `''`, `[]`) — there is no error,
   no log line, no visible signal anywhere that a registration step was skipped.
3. A site can have its OWN i18n fully working (a client Insights' `stm_get_current_language()` /
   `bi_html_lang_attributes()` correctly resolve `/ar/`, `/nl/`, etc. everywhere else in
   `functions.php`) while every SEO-God-plugin feature that depends on the generic filter chain
   (`seo_god_get_option_for_current_language()`, and by extension the FAQ block's per-language
   title/disclaimer options) silently stays on the base/English value forever, because nobody
   ever wrote the ~15-line bridge.
4. Confirmed empirically, zero grep hits in `a client-platform`'s `wordpress/theme/functions.php`
   for any of the three filter names, despite 8+ other STM-dependent helpers already living in
   the same file (`bi_stm`, `bi_html_lang_attributes`, `bi_locale_url`, `bi_number_format_i18n`,
   `bi_get_type_title_translation`, etc.).

## Key Concepts

- **Extension-point filter with an inert default.** A `apply_filters($tag, $default)` call
  designed for third-party registration is functionally indistinguishable, from the outside,
  between "no third-party wants to register" and "a third party exists and SHOULD register but
  nobody wrote the glue code yet." Both produce the exact same `$default` return value.
- **Shared-plugin-across-many-sites blind spot.** SEO God ships as one WordPress plugin
  installed on many different customer sites, each potentially running a different multilingual
  plugin (or none). The plugin repo cannot know or fix a per-site integration gap — that fix
  can only live in the site's own theme/config. A bug report about this class of gap will
  always look, from inside the plugin's own test suite, like "working as designed" (and it
  literally is — `seo_god_get_option_for_current_language()`'s unit tests already passed before
  this fix, because they test the filter CHAIN, not whether any site actually wired STM into it).

## Key Relations

- Registering STM against these 3 filters is structurally identical to the 8 existing
  `stm_get_current_language()`-based helpers already in `functions.php` — same defensive
  `function_exists()`-at-call-time pattern, same site-known fixed language list
  (`en/nl/de/fr/ar/zh`, matching every `bi-*-i18n.php` seed file's hardcoded array).
- `FAQ_Meta_Helper::localize_ui_string()` (new in this fix) and
  `FAQ_Meta_Helper::localize_category_label()` (pre-existing) are two INDEPENDENT localization
  mechanisms in the same plugin file, solving different halves of the same class of bug:
  `localize_ui_string()` is a portable, plugin-internal static translation table for strings
  that have no per-site admin-configurable option to begin with (there's no WP-admin field for
  "Enable FAQs" button text); `seo_god_get_option_for_current_language()` is for strings the
  site admin CAN configure per-language (FAQ title, disclaimer) via `wp_options`. Both routes
  depend on the SAME underlying `seo_god_get_current_language()` call, so the missing STM
  registration silently broke both simultaneously.

## Implications for Jengo

- When diagnosing an "X ignores the page language" bug on ANY SEO-God-plugin-integrated site
  (not just a client Insights — check `class-multilingual-helper.php`'s doc comment for the
  generic filter names), grep the SITE's own theme/config for the three filter names BEFORE
  assuming the plugin itself needs a code change. If the grep is empty and the site runs a
  multilingual plugin outside the 5 natively-supported ones, the fix is almost always this
  same ~15-line registration bridge, not a plugin-side rewrite.
- More generally: any time a codebase exposes a generic "register your own provider" filter/
  hook specifically so a third party can plug in, always verify the ACTUAL consuming
  integration was written — the filter existing and being correctly designed proves nothing
  about whether anyone did the second, unglamorous half of the job.

## Connections to Existing Knowledge

- Distinct from, but adjacent to, the many `a client-i18n-*` and `stm-hreflang-*` gaps already
  tracked in memory (those are missing translation ROWS/seed data on an already-wired pipeline;
  this is a missing PIPELINE WIRING with translation infrastructure already present on both
  sides).
- Same "silent no-op filter" shape as
  `jengo-knowledge-private/knowledge/stale-comment-claiming-shared-content-locates-missing-wiring.md`
  (a different repo, same underlying failure mode: code correctly built an extension point, but
  the specific integration nobody wrote is invisible without an explicit cross-repo grep).

## Actionable Takeaways

- Added `wordpress/theme/inc/tests/seo-god-stm-bridge-smoketest.php` (a client-platform) which
  loads the REAL `class-multilingual-helper.php` from the sibling `seo-god` checkout as the
  actual consumer, not a reimplementation — this is a stronger regression guard than testing
  either side in isolation, and the pattern is reusable for any future cross-repo filter-bridge
  fix in this ecosystem.
- Practical note: when production serves an intercepting placeholder in front of WordPress, use the test site, not production, for any live i18n/RTL verification.
