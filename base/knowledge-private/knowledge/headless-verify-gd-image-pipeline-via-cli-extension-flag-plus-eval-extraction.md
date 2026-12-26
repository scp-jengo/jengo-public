---
title: Headless-verify a GD image pipeline via CLI extension flag + marker-extracted eval, without full framework bootstrap
source: task 869ehpfc5 (a client Insights, brand image crop derivatives), 2026-08-14
type: framework
date_integrated: 2026-08-14
tags: [headless-verification, php, gd, wordpress, verification-gate, testing]
relevance_to_jengo: closes two related gaps in the "headless verification without a live environment" pattern family already documented across many a client-platform tasks — a missing PHP extension the host's default CLI lacks, and a target function embedded inside a huge framework-coupled file (WordPress theme functions.php) that can't be `include`d standalone without a full WP bootstrap.
---

# Headless-verify a GD image pipeline via CLI extension flag + marker-extracted eval

## Core Claims

1. A PHP CLI install can have an extension's `.dll`/`.so` physically present in its `ext/` directory while `php.ini` never loads it — `php -m` shows it missing, but it is one `-d extension=...` flag away from being available, with zero permanent config change.
2. A single target function (or a short, cohesive block of functions) can be extracted verbatim out of a huge file that would fatal on a bare `include` (because the file's top level calls dozens of undefined framework functions like `add_action()`), by locating stable text/line markers around the block and `eval()`-ing just that slice after stubbing the handful of framework calls the block itself actually makes.
3. Testing the REAL extracted code (not a hand-written re-implementation of the same algorithm) is what makes this evidence for the VERIFICATION GATE — a parallel re-implementation only proves the tester understood the spec, not that the shipped code is correct.

## Key Concepts

- **CLI-flag extension load (`php -d extension_dir=... -d extension=php_gd.dll script.php`):** loads an extension for exactly one process invocation, without touching the shared `php.ini` other concurrent sessions on the same host may depend on staying in its current (possibly intentionally minimal) state.
- **Marker-extraction eval:** read the source file as a line array, find the start line by an exact `strpos($line, 'function foo(') === 0` (or a `const`/comment-header match), find the end line the same way against the NEXT top-level symbol after it, `implode()` the slice, and `eval()` it. This works because PHP function/const definitions are self-contained statements — no partial-brace risk as long as the slice boundary lands on a top-level statement boundary, which a `function `/`const ` prefix match guarantees.
- **WP-surface stub shim:** a WordPress theme's `functions.php` calls dozens of WP core functions at parse time and inside its own functions. To eval just one block, stub ONLY the handful of WP functions that specific block's functions actually call (`get_option`, `update_option`, `wp_get_upload_dir`, `wp_parse_url`, `trailingslashit`, `wp_make_link_relative`, `wp_mkdir_p`, plus any custom sibling function like `bi_log_image_failure`) — not the whole WP API surface.

## Architecture / Mechanism

```php
// 1. Load a present-but-unloaded extension for this one run only:
php -d extension_dir="C:/tools/php85/ext" -d extension=php_gd.dll script.php

// 2. Inside script.php — stub the small WP surface the target block needs:
function get_option($k, $d = false) { return $GLOBALS['__options'][$k] ?? $d; }
function update_option($k, $v, $autoload = true) { $GLOBALS['__options'][$k] = $v; return true; }
function wp_get_upload_dir() { return ['basedir' => sys_get_temp_dir() . '/x/uploads', 'baseurl' => 'http://example.test/uploads']; }
// ...

// 3. Extract the real block by line markers, not by hand-copying it:
$lines = file(__DIR__ . '/wordpress/theme/functions.php');
$start = null; $end = null;
foreach ($lines as $i => $l) {
    if ($start === null && strpos($l, 'const BI_CROP_FAILURES_OPTION') === 0) { $start = $i; }
    if ($start !== null && $end === null && $i > $start && strpos($l, "add_action( 'bi_build_image_crops'") !== false) { $end = $i; break; }
}
eval(implode('', array_slice($lines, $start, $end - $start)));

// 4. Exercise the REAL functions with real inputs (real GD-written JPEGs, real WebP outputs),
//    assert on the real output file's getimagesize(), not just the function's boolean return.
```

## Implications for Jengo

- Before writing "not verified: no GD/no test environment" into a `feedback`-status comment, check `php -m` AND the extension directory (`php -r "echo ini_get('extension_dir');"` then `ls` it) — a missing extension in `php -m` is not proof the binary can't run it, only that it isn't loaded by default.
- This generalizes beyond GD/PHP: any interpreted-language CLI on this host may have an extension/module physically installed but not auto-loaded (Python `ModuleNotFoundError` after a `pip install` gap is the same shape, just via a different remediation). The general move is "check whether the capability is truly absent, or just not the default configuration," before downgrading verification confidence.
- The marker-extraction-eval technique is specifically valuable for WordPress theme/plugin code (this repo's `wordpress/theme/functions.php` is 2000+ lines with framework calls threaded throughout) but applies to any large procedural file where the function(s) under test have a small, identifiable WP/framework-API footprint.
- Always assert on the REAL output artifact (`getimagesize()` on the written file), not just the function's own return value — a function can return `true` while writing a corrupt or wrong-dimension file if there's a latent bug in the arithmetic feeding the GD calls.

## Connections to Existing Knowledge

- Extends the "headless verification without a browser/live environment" pattern family already cataloged in `jengo-system-private/CLAUDE.md` (`headless-verify-json-contract-via-seeded-throwaway-db-instead-of-browser.md`, `headless-verify-internal-startup-migration-via-projectreference-console-harness.md`, and siblings) — same underlying principle (find the smallest real harness that exercises the actual shipped code) applied to a PHP/GD/WordPress context instead of a .NET/DB context.
- Sibling to `headless-orchestration-no-browser-mcp-transient-playwright-install.md` — both are "the tool looks absent, but a scoped local install/flag makes it available" gotchas.

## Actionable Takeaways

- Add this pattern to the CLAUDE.md headless-verification bullet list (done this session, see `jengo-system-private` commit) so future PHP/WordPress image-processing or other GD-touching tasks don't default to "unverifiable" when GD is merely unloaded, not absent.
- When a target function lives inside a huge framework-coupled file, prefer marker-extraction-eval of the REAL code over a parallel re-implementation for verification — the whole point of the VERIFICATION GATE is proving the shipped code works, not a spec-equivalent stand-in.
