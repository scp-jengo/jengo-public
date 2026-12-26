---
title: seo-god standalone PHP tests break when one plugin class references another class's constant
source: task 925 (JengoWork board TH4kxW4hX0), seo-god repo, PR #865
type: discovery
date_integrated: 2026-09-07
tags: [seo-god, wordpress-plugin, php-testing, test-isolation]
relevance_to_jengo: seo-god's wordpress-plugin has 36 standalone (PHPUnit-free) test files, each hand-stubbing only the WP core functions it needs and `require`-ing only the specific class file(s) under test — not the whole plugin. A cross-class reference silently breaks that isolation for every OTHER file's test, not just the one you're editing.
---

# seo-god standalone tests break on cross-class constant references

## Core Claims

1. `wordpress-plugin/seo-god/tests/test-*.php` files are standalone (`php tests/test-X.php`,
   no PHPUnit, no WP bootstrap) — each stubs the small set of WP core functions it calls and
   `require_once`s only the specific class file(s) it's testing.
2. If class A (e.g. `class-optimizer-admin.php`) references a constant or method on class B
   (e.g. `SEO_God_Team_Testimonials_Shortcode::MAX_MEMBERS`) that isn't `require`d by A's own
   test file, A's test throws a fatal "Class not found" the moment that code path runs —
   even though the reference is completely correct in the real, fully-loaded plugin.
3. This breaks the OTHER file's test (`test-register-setting-sanitization.php`, which tests
   class A), not the new file's own test — easy to miss if you only run the new test you just
   wrote.

## Key Concepts

- **Standalone test isolation**: this repo trades PHPUnit/WP-bootstrap overhead for hand-rolled
  per-file stubs; the cost is that cross-class references are only as safe as every test file's
  own `require` list.
- **Full-suite regression baseline**: before trusting a new file's test pass, run the ENTIRE
  `tests/*.php` directory (36 files as of 2026-09) and diff the failing-file list against the
  same run on unmodified `origin/develop` — the delta, not the raw fail count, is what proves
  "no regression" (this repo currently has ~11 pre-existing failures unrelated to any single
  change, likely PHP-version drift on the CLI used).

## Implications for Jengo

- When adding a new class in this plugin that a settings/admin file needs to reference (a
  shared count, a shared default), prefer a literal value with an explanatory comment
  (`3 /* SEO_God_X::MAX_Y */`) over a live cross-class constant reference, UNLESS the admin
  file's own test harness already `require`s that class.
- Always run the full standalone suite (not just the new test) after any change to a
  widely-shared file like `class-optimizer-admin.php`, and always diff against a fresh run on
  unmodified `origin/develop` before treating any failure as your own regression.

## Connections to Existing Knowledge

- Sibling pattern to `[[a client-i18n-followup-chain-shared-block-at-scope-boundary]]`-style
  "a file's own history is not proof it's independent of siblings" gotchas — same root cause
  (assuming a naturally-coupled file's test coverage travels with it) in a different repo.

## Actionable Takeaways

- Grep for `::` cross-class references in any file you touch inside
  `wordpress-plugin/seo-god/includes/`, and check whether the SAME file's own dedicated test
  (if one exists) `require`s the referenced class before relying on it.
