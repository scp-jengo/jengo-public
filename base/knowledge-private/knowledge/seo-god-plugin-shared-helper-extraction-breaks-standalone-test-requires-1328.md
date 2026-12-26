---
title: Extracting shared PHP logic in seo-god plugin breaks standalone tests that require the source file directly
source: task 1328 (seo-god), PR #826
type: pattern
date_integrated: 2026-09-03
tags: [seo-god, wordpress-plugin, php, testing, refactor]
relevance_to_jengo: applies to any future DRY-up of duplicated logic across seo-god plugin classes
---

# Extracting shared PHP logic in seo-god plugin breaks standalone tests that require the source file directly

## Core Claims

1. `wordpress-plugin/seo-god/tests/*.php` files are standalone, WP-stub-based scripts run via
   `php tests/test-N-name.php` — they do NOT boot the plugin through `seo-god.php`'s
   `require_once` chain. Each test file hand-picks its own `require_once` list of the exact
   source files it needs.
2. When a private method is extracted out of one class into a new shared helper class (e.g.
   `SEO_God_Description_Extractor::extract()` pulled out of `class-schema-injector.php`), every
   test file that directly `require_once`s the ORIGINAL class file — not just the one test file
   that was written for that original class — breaks with `Class "X" not found`, because it never
   picks up the new helper file automatically.
3. This is silent until the test is actually run: `php -l` (syntax lint) does not catch it, since
   the missing class only matters at runtime when the method is invoked via reflection or a real
   call path.

## Key Relations

- Task 1325 (PR #825) introduced `extract_clean_description()` as a private method on
  `SEO_God_Schema_Injector`. Task 1328 (PR #826) extracted it into a shared
  `SEO_God_Description_Extractor` class so `SEO_God_Meta_Tags` could reuse it too.
- Grepping `tests/` for every file that `require_once`s the class being refactored (not just the
  class's own dedicated test file) found 3 additional affected files:
  `test-1122-speakable-schema.php`, `test-1325-webpage-schema-clean-description.php`,
  `test-schema-multilingual.php` — none of these test the description-extraction feature itself,
  they just happen to instantiate `SEO_God_Schema_Injector` for unrelated schema assertions
  (speakable schema, multilingual FAQ) and transitively call `get_post_description()`.

## Implications for Jengo

Before extracting/moving any method out of a class in this plugin:
1. `grep -rl "class-<name>.php" wordpress-plugin/seo-god/tests/` to find every test file that
   directly requires the source file being touched.
2. Run the FULL test suite (not just the one test file written for the current task) before and
   after the change, since a `Class not found` fatal is easy to miss if you only re-run the test
   you were focused on.
3. Add the new shared-helper `require_once` to every affected test file's stub block, in the same
   relative order `seo-god.php`'s own loader uses (helper before the class that consumes it).

## Connections to Existing Knowledge

- Sibling fix: task 1325/PR #825 (`ownernl-meta-description-raw-dump-1322-pr5-merged.md`,
  see also `ownernl-datemodified-schema-1103-pr805-pr1-review.md` cluster for other
  seo-god schema work).
- General principle this instantiates: a refactor's "did I break anything" check must be scoped to
  actual require/import graphs, not just the file that was semantically related to the task.

## Actionable Takeaways

Run `grep -rl "<source-file>.php" tests/` as a standard step before any class-extraction refactor
in this plugin, and treat "all 32 standalone test files still exit 0" as the real regression gate
— not just the tests semantically tied to the task.
