---
title: Editing a shared WP plugin bootstrap file (uninstall.php/seo-god.php) can silently break an unrelated existing test's fake stub
date: 2026-08-21
task: SEO God task 558 (attribution widget), PR #682
tags: [seo-god, wordpress-plugin, testing, regression]
---

## What happened

Task 558 added `DROP TABLE IF EXISTS {$wpdb->prefix}seo_god_attribution...` lines to
`wordpress-plugin/seo-god/uninstall.php` (cleanup for the new attribution widget's local
tables). `php -l` was clean and the new feature's own standalone test
(`tests/test-558-attribution-widget.php`) passed 26/26. But re-running the **full** existing
`tests/test-*.php` suite (a step this repo's own agent protocol requires) surfaced a real
regression in an unrelated, pre-existing test:
`tests/test-869efjugq-prefix-globals.php` boots `uninstall.php` inside a subprocess against a
hand-rolled `FakeWpdb` stub. That stub only defined `$postmeta` and `$queries` — it had never
needed `->prefix` before, because nothing in `uninstall.php` had ever referenced
`$wpdb->prefix`. My new `DROP TABLE` line was the first code in that file to touch it, which
triggered a PHP "Undefined property" warning inside the subprocess, which the test's own
assertion ("uninstall.php runs without fatal errors", checked by looking for clean JSON output)
correctly flagged as a failure — the raw warning text polluted the subprocess's stdout before
the JSON payload.

The same edit also changed two hardcoded counts the test asserts on: the total number of
plugin options deleted (25 → 28, since 3 new attribution options were added to the delete
list) and the total number of `$wpdb->query()` calls uninstall.php makes (1 → 3, for the two
new `DROP TABLE` statements).

## Why this is easy to miss

- `php -l` only checks syntax, not runtime property access — an undefined property is a
  warning, not a parse error.
- The new feature's own test file passes independently; it has no reason to know about a
  completely different test file's stub.
- Build/lint gates for a WP plugin (no compiler, no static type system) give you very little
  signal here — the ONLY thing that catches this class of regression is actually **running**
  every existing standalone test file, not just linting or running your own new one.

## The fix

Two things, both in the pre-existing test file (not a workaround — an honest update to match
the new, correct behavior of `uninstall.php`):
1. Add `public $prefix = "wp_";` to the test's `FakeWpdb` stub, mirroring the real `$wpdb`.
2. Update the hardcoded assertion counts (25→28 options, 1→3 queries) and add explicit
   assertions that the two new `DROP TABLE` queries actually appear — don't just bump the
   count and call it done, assert the actual new behavior too.

## Reusable takeaway

Any change to a WP plugin's shared bootstrap-style files (`uninstall.php`, the main plugin
file, anything with its own dedicated `FakeXWpdb`/stub-based standalone test) needs the
**full** existing `tests/test-*.php` suite re-run before finishing, not just the new feature's
own test — a hand-rolled fake stub in an unrelated test can be incomplete in exactly the
dimension your new code newly depends on, and nothing except actually executing that test will
surface it. See also `[[abandoned-worktree-reuse-reintroduces-cut-scope]]` for a related "the
only real gate is actually running things, not just linting" pattern, and the SEO God WP
plugin's existing per-feature standalone-test convention this repo already uses (e.g.
`class-ai-traffic-tracker.php` / `tests/test-869e-ai-traffic-tracker.php`, referenced as PR
#669 for sibling task 561 — used here purely as a schema/pattern reference, not a hard
dependency, since the task description explicitly allowed either task's dashboard panel to
land first).
