---
title: simple-translation-manager's FakeWpdb can't parse aliased/subquery SQL — test the template directly via include instead
source: task 869enr71g (simple-translation-manager, 2026-08-23)
type: discovery
date_integrated: 2026-08-23
tags: [testing, phpunit, wordpress, simple-translation-manager, fakewpdb, template-testing]
relevance_to_jengo: applies to any future task touching Admin::page_translations() or another admin page issuing table-aliased/subquery SQL in this repo — the obvious "seed FakeWpdb, call the page method, assert on HTML" pattern silently produces a false-empty test.
---

# simple-translation-manager's FakeWpdb can't parse aliased/subquery SQL

## Core Claims
1. `tests/Fakes/FakeWpdb.php`'s `select()` method is a single-regex SQL parser (`SELECT cols FROM table (WHERE col = val AND ...)`) built to cover the *simple* queries most of the plugin's classes issue. It has no support for a table alias (`FROM wp_stm_strings s`) or a subquery in the SELECT list (`(SELECT COUNT(*) ...) as translated_count`).
2. `Admin::page_translations()` (the Translation Strings admin screen) issues exactly that shape of SQL — `SELECT s.*, (SELECT COUNT(*) ...) as translated_count FROM {$table} s WHERE {$where_sql}` — for both its `$total_items` count query and its main `$strings` query. It also seeds `$where` with a literal `'1=1'` tautology base condition.
3. Consequence: seeding `stm_strings`/`stm_translations` rows into `FakeWpdb` and calling `Admin::page_translations()` NEVER returns them — `$strings` is always `[]` (the outer regex fails to match the aliased FROM clause, `select()` returns `[]` before the WHERE-splitting logic ever runs, and even if it matched, `1=1`'s naive `col='1', val='1'` parsing would filter every row out since no column is literally named `1`). This produces the template's "No strings found" empty-list branch regardless of what's seeded — every existing call site (`AdminFormHandlersTest::test_page_translations_reads_get_filters`) only ever exercised that empty branch, silently, with no test failure to signal the gap.

## Key Concepts
- **False-empty test, not a false-pass test**: nothing errors. `get_results()` on unparseable SQL returns `[]`, which is a perfectly valid "no strings match this filter" result from the template's point of view — a reviewer skimming test names/counts sees a passing `page_translations()` test and reasonably assumes the list-rendering path (with rows) is covered. It isn't.
- **PHP `include` shares the calling scope's local variables** — `Admin::page_translations()` calls `include STM_PLUGIN_DIR . 'templates/admin-translations.php';` at the end of a method, and the template reads `$strings`, `$languages`, `$translations_map`, etc. directly as if they were its own locals. This means a test can `include` the exact same template file directly, having first `extract()`ed a hand-built `$vars` array into local scope — no `page_translations()` call, no `$wpdb` involvement at all — and it exercises the REAL template file, not a reimplementation.

## Architecture / Mechanism
Confirmed while adding placeholder-fallback rendering to `templates/admin-translations.php` for task 869enr71g. Tried the obvious pattern first (seed `FakeWpdb` with `stm_strings`/`stm_translations` rows matching the LanguagesScreenTest/AdminFormHandlersTest convention, call `Admin::page_translations()`, assert on the HTML) — the returned HTML always showed the empty-list branch no matter what was seeded. Traced it to `FakeWpdb::select()`'s regex (`/SELECT\s+(?:DISTINCT\s+)?(.+?)\s+FROM\s+(\S+)(?:\s+WHERE\s+(.+?))?.../is`) failing on `FROM {$table_strings} s` — `(\S+)` greedily consumes the whole non-space table name, leaving a literal ` s` before `WHERE` that the optional WHERE-group can't match past, so the whole regex fails end-to-end and `select()` hits its `if (!preg_match(...)) return [];` early-out.

Working alternative used instead: a new `tests/TranslationsScreenTest.php` that
1. Unit-tests the new pure decision logic (`Admin::get_translation_placeholder()`) directly — zero WP/DB stubbing needed, since it's a plain 2-argument function.
2. Renders `templates/admin-translations.php` directly: stubs the handful of WP escaping/nonce functions the template calls (`esc_html`, `esc_attr`, `esc_url`, `selected`, `admin_url`, `wp_nonce_field`, `absint`, `add_query_arg`), hand-builds `$strings`/`$languages`/`$translations_map`/`$default_lang_code` as plain PHP objects/arrays (no `FakeWpdb` involved at all), `extract()`s them into a private helper method's local scope, then `ob_start(); include STM_PLUGIN_DIR . 'templates/admin-translations.php'; return ob_get_clean();`.

## Implications for Jengo
- Before assuming a "call `Admin::page_X()`, assert on the returned HTML" test genuinely exercises the with-data path on THIS repo, check whether the page's own SQL uses a table alias or an embedded subquery in the SELECT list — `FakeWpdb`'s parser silently can't represent either, and the resulting empty-list HTML looks like a legitimate assertion target, not a red flag.
- When it does hit this limitation, don't try to extend `FakeWpdb`'s regex to cover it (a real SQL-aliasing/subquery parser is a rabbit hole disproportionate to a UI-template test) — render the template directly via the `include`-shares-scope technique instead. It's the same technique the real page method already relies on, so it's testing the actual production code path, not a stand-in.
- Isolate assertions to one `<td>`/cell at a time (`strpos()`-bounded substring extraction to the next `</td>`, not a single spanning lazy regex across the whole `$html` blob) when a template repeats a per-language block — a `.*?` regex anchored on one language's marker can silently walk past that language's own closing tag and match content belonging to a LATER language's cell, producing a false pass/false fail that has nothing to do with the language actually being asserted on.

## Connections to Existing Knowledge
- `headless-verify-wp-stm-seed-idempotency-via-fakewpdb-stub.md` — a different STM repo test-infrastructure pattern (a custom minimal in-memory stub, purpose-built for one seed file's exact query shapes) reached for the same root cause from the opposite direction: rather than trying to make a generic fake handle arbitrary SQL, write only as much fake as the specific queries under test actually need. This doc's `include`-the-template-directly technique is the equivalent move for a page-rendering (not DB-write) test — skip the DB layer's SQL entirely rather than trying to make it more capable.

## Actionable Takeaways
- On this repo, for any future test touching a page/handler whose SQL contains a table alias (`FROM x t`) or a `(SELECT ...) as col` subquery, check `FakeWpdb::select()`'s regex compatibility FIRST (or just try seeding + asserting and confirm you actually get non-empty results) before trusting a "renders with data" test as real coverage.
- Prefer the direct-`include` template-rendering pattern for admin page templates whose data-fetching method's SQL can't be represented by `FakeWpdb` — it's lower-effort than extending the fake and it tests the real template file.
