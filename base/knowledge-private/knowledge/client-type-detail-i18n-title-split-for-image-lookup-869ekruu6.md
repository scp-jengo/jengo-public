---
title: a client type detail page i18n fix needed a title variable split — display text vs. Wikimedia image-lookup key
source: ClickUp task 869ekruu6, 2026-08-19
type: pattern
date_integrated: 2026-08-19
tags: [a client-insights, i18n, wordpress, opt-in-wiring-gap, image-search]
relevance_to_jengo: extends the a client Type/Category translation read-side-gap cluster (869ekr5qt, 869ekr8fb) with a nuance the prior two fixes didn't need to handle — translating a value that is ALSO used as an external search key
connections: [a client-category-taxonomy-template-bypasses-translation-helper-869ekr8fb, a client-home-type-category-translation-readside-gap-still-open-869ekr5qt, a client-insights-stm-installed-but-theme-never-calls-it]
---

**Third and final instance of the cluster (2026-08-19).** 869ekr5qt (homepage) and 869ekr8fb
(category page) already established the pattern: a per-post/per-term translation exists via
`stm_get_post_translation()`/`bi_get_term_translation()`, but the rendering template reads
`get_the_title()`/`get_the_content()`/`$term->name` raw. `single-bcc_type.php` (Type detail
page) had the exact same gap, confirmed by the 869ekr8fb knowledge doc's own follow-up grep:
9 raw call sites (`get_the_title()`, `the_title()`, `get_the_content()`), zero calls to the
STM getter.

## What was different this time

Unlike the homepage/category fixes, `single-bcc_type.php` reuses its own `get_the_title()`
value (`$_title`) as an **external search key** — `bi_remote_type_image($_title)` (a Wikimedia
Commons lookup) and a `preg_match('/(\d+)/', $_title, ...)` against a hand-maintained
per-type-number Wikimedia file map. Blindly swapping every `$_title` use for a translated
value would risk the Commons search silently failing whenever a translated model name/number
diverges from the literal English string the image map/API expects — a real (if narrow)
regression the two prior fixes never had to consider, since neither of them fed a translated
value into an external image search.

## The fix

Split into two variables at the point of first use:
```php
$_title_en = get_the_title();                          // raw English — image-lookup key
$_title    = function_exists( 'bi_get_type_title_translation' )
    ? bi_get_type_title_translation( $type_id, $_title_en )
    : $_title_en;                                        // translated — everything display-facing
```
`$_title_en` feeds ONLY the Wikimedia regex match and `bi_remote_type_image()` calls.
`$_title` (translated, falls back to English) feeds every genuinely display-facing use: H1,
breadcrumb, JSON `hero.title`, `story_intro` text, and gallery/strip caption fallbacks.

## Reuse

When adding a translation read-side fix to a template, don't assume every use of the value
under `get_the_title()`/`get_the_content()` is safe to blindly redirect through the new
translated getter. Grep every use site first: if the SAME variable is also passed into an
external search call, a regex/lookup-table match keyed on the literal English string, or any
other non-display consumer, split it into an explicit `_en` (raw) and translated pair rather
than translating the single shared variable — otherwise the fix can silently break the
non-display consumer for locales where the translation genuinely differs from the English
original, with no test coverage catching it (a getter-level standalone harness proves the
getter's own fallback/translation logic, not this kind of call-site coupling).

## Verification note

Followed the repo's own convention from 869ekr5qt (PR #1125): a standalone `test_<taskId>_*
_harness.php` at repo root, stubbing `stm_get_current_language()`/`stm_get_post_translation()`
and extracting the real getter functions out of `functions.php` via regex+`eval` so the
harness can never silently drift from the shipped implementation. No live browser check was
possible — the fix isn't deployed anywhere and no translation is seeded for a specific type on
the test server, same situation the two prior sibling PRs (#1124, #1125) were in at review
time. Status moved to `review` (not `testing`) on that basis, consistent with a fresh
(non-merged) PR.
