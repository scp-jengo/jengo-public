---
title: A WordPress ABSPATH guard silently exit(0)s a standalone PHP test harness with zero output — looks like "nothing happened", not a failure
source: task 869efjuhx (simple-translation-manager, wp_parse_url fix)
type: pattern
date_integrated: 2026-08-08
tags: [wordpress, php, testing, verification, headless, abspath]
relevance_to_jengo: any standalone (non-PHPUnit) verification harness written for a WordPress plugin file that carries an ABSPATH guard, especially right after a repo-wide ABSPATH-guard rollout task
---

# ABSPATH guard silently kills a standalone test harness — zero output, exit 0

## Core Claims

1. `if (!defined('ABSPATH')) exit;` at the top of a WordPress plugin file does exactly
   what it's designed to do when a bare `php the-file.php` (or a `require_once` from a
   script that never defined `ABSPATH`) hits it: the process exits with code **0** and
   **prints nothing at all** — no warning, no fatal error, no stack trace.
2. This is trivially indistinguishable from "the script ran and had nothing to report"
   unless you already suspect the guard exists. A script with `echo` markers after the
   `require_once` (mine had `echo "D\n"` right after the require) simply stops producing
   output at that exact line, with the process reporting success.
3. `php -l` (lint) does **not** catch this — the file is syntactically valid PHP; the
   guard is a runtime `exit()`, invisible to static lint.
4. It only surfaces on files that actually carry the guard. In this repo the trap is new
   as of task 869efjuhb (2026-08-07), which added `if (!defined('ABSPATH')) exit;` to
   `includes/class-language-switcher.php` (among 4 other files) to satisfy Plugin Check's
   `missing_direct_file_access_protection` rule — the very next task touching that file
   (this one) hit the trap immediately in a freshly-written verification script.

## Architecture / Mechanism

Reproduced in isolation:
```php
<?php
echo "A\n";
require_once 'includes/class-settings.php';       // no guard -> prints "B"
echo "B\n";
require_once 'includes/class-language-switcher.php'; // HAS the guard, ABSPATH undefined
echo "C\n";                                         // <-- never reached, no error either
```
Output is exactly `A\nB\n`, exit code 0. The `require_once` "succeeds" from PHP's own
perspective — the file was found and parsed fine — it's the guard's own `exit;` statement
inside the required file's top-level code that ends the whole process.

## Implications for Jengo

- Before writing ANY standalone (non-bootstrap.php, non-PHPUnit) verification script that
  `require_once`s a WordPress plugin file, grep the target file's first ~20 lines for
  `ABSPATH`. If present, `define('ABSPATH', '/tmp/wp/');` (any non-empty string) before
  the require — one line, not a real WordPress bootstrap.
- If a freshly-written verification script produces **zero output and exit 0**, and it
  requires a WP plugin file, do not read that as "the script has nothing to assert" —
  treat it as a red flag and bisect with `echo` markers immediately after each
  `require_once` to find exactly which include silently killed the process, same as
  bisecting a fatal error.
- This repo's `tests/bootstrap.php` (PHPUnit) deliberately does NOT require
  `class-language-switcher.php` at all — it's why the class has zero PHPUnit coverage
  (it also extends `WP_Widget`, requiring a separate stub). A one-off standalone harness
  with its own minimal `WP_Widget` stub + `ABSPATH` define is the practical way to
  reflection-test a private static method on such a class without expanding the shared
  bootstrap.

## Connections to Existing Knowledge

- `wp-abspath-guard-verify-via-direct-cli-execution.md` — the inverse case: there, the
  silent `exit` on a missing `ABSPATH` is the *desired, verified* security behavior (proving
  a script can't be hit by a bare unauthenticated HTTP request). Here, the exact same
  mechanism is an *obstacle* to work around when the goal is exercising the code behind
  the guard, not proving the guard blocks access to it.
- `self-bootstrapping-cli-test-abspath-guard-as-noop-after-self-define.md` — placing the
  guard as a no-op in a file that already self-defines `ABSPATH`. Different scenario (that's
  about adding the guard without breaking an existing self-bootstrapping script); this doc
  is about writing a *new* harness against an *already-guarded* file.
- `php-namespace-must-precede-abspath-guard-placement.md` — confirms `namespace STM;` in
  `class-language-switcher.php` must precede the guard line, which is exactly the layout
  this task's file already has (guard on line 14, right after `namespace STM;` on line 12).

## Actionable Takeaways

- New standalone WP-plugin verification script + a target file with `if (!defined('ABSPATH'))
  exit;` → always `define('ABSPATH', ...)` first, before any `require_once` of the guarded
  file.
- Zero-output-exit-0 from a script that requires a guarded WP file is a diagnostic signal,
  not an empty-but-valid result — bisect with echo markers rather than assuming a logic bug
  elsewhere in the harness.
