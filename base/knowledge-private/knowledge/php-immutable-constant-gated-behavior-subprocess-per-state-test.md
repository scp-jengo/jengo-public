---
title: Testing PHP code gated by an immutable constant (WP_DEBUG-style) via subprocess-per-state
source: task 869efjugu (SEO God plugin, "Replace error_log() with conditional WP_DEBUG logging")
type: pattern
date_integrated: 2026-08-08
tags: [testing, php, wordpress, plugin-check, standalone-test]
relevance_to_jengo: recurring WordPress Plugin-Check-fix task family (869efjug*) needs a standalone,
  PHPUnit-free way to prove a WP_DEBUG-gated (or any immutable-constant-gated) code path actually
  branches both ways, without a live WP environment or a mocking extension.
---

# Testing PHP code gated by an immutable constant via subprocess-per-state

## Core Claims

1. A PHP `define()`d constant (like WordPress's `WP_DEBUG`) cannot be redefined within one
   process — so a single test script cannot exercise "undefined", "false", and "true" states
   back-to-back the way a normal boolean variable test would.
2. PHP's built-in `error_log()` cannot be mocked/stubbed in the global namespace without an
   extension like `runkit`/`uopz`, which is typically not installed in these standalone,
   PHPUnit-free test scripts used across this repo family.
3. Both problems are solved together: (a) redirect `ini_set('error_log', $tmpFile)` so the
   *real* `error_log()` writes somewhere inspectable, and (b) spawn one child process per
   constant-state via `proc_open()`, passing the desired state through an environment variable
   (`SEO_GOD_TEST_CASE=undefined|false|true`) since each child gets a fresh PHP constant table.

## Key Concepts

- **Subprocess-per-state testing**: when the thing under test depends on a value that is
  immutable for the lifetime of a process (a `define()`d constant, a value read once at
  bootstrap into a static/global), don't try to reset it — re-invoke the same script as a
  child process with the state selected via environment variable, and aggregate the children's
  exit codes/stdout in the parent.
- **Source-extraction-via-eval**: rather than stubbing an entire plugin's bootstrap chain
  (dozens of WordPress hook/function calls) just to reach one small helper function defined in
  the main plugin file, regex-extract the function's source text directly from the real file
  and `eval()` it in the test process. This tests the REAL production code (a regression in the
  real function fails the test) without paying the cost of mocking an entire framework.
- **ini-redirect-and-inspect for un-mockable built-ins**: for PHP built-ins that can't be
  namespaced away or mocked without an extension, look for an `ini_set()` lever that changes
  where the built-in's side effect lands (`error_log` ini directive → arbitrary file path),
  then assert on that side effect (file size / content) instead of trying to intercept the call.

## Architecture / Mechanism

```php
$case = getenv('SEO_GOD_TEST_CASE');
if ($case === false) {
    // parent: fan out to 3 children, one per WP_DEBUG state
    foreach (array('undefined', 'false', 'true') as $state) {
        $proc = proc_open(PHP_BINARY . ' ' . __FILE__, $descriptors, $pipes, null,
            array_merge($_ENV, array('SEO_GOD_TEST_CASE' => $state)));
        // collect stdout + exit code
    }
    exit($failures === 0 ? 0 : 1);
}
// child: define the constant for THIS state only, then test
if ($case === 'true')  { define('WP_DEBUG', true); }
if ($case === 'false') { define('WP_DEBUG', false); }
// 'undefined' -> leave it undefined

$source = file_get_contents('seo-god.php');
preg_match('/function seo_god_log\(.*?\n    \}/s', $source, $m);
eval($m[0]);  // now the REAL seo_god_log() exists in this process

$logFile = tempnam(sys_get_temp_dir(), 'x');
ini_set('error_log', $logFile);
seo_god_log('test message');
$wrote = filesize($logFile) > 0;   // assert against $case
```

Full working example: `wordpress-plugin/seo-god/tests/test-869efjugu-conditional-wp-debug-logging.php`
in the seo-god repo.

## Implications for Jengo

- Any future `869efjug*`-style Plugin-Check task that introduces a `defined('WP_DEBUG') &&
  WP_DEBUG`-gated helper (or any other immutable-constant-gated behavior — `WP_CACHE`,
  `DOING_CRON`, a plugin's own `MYPLUGIN_DEBUG` constant) should reach for this pattern instead
  of either (a) skipping the "does it actually toggle" assertion and only checking `php -l`, or
  (b) trying to stub the entire plugin bootstrap to reach one helper function.
- This generalizes beyond WordPress: any PHP codebase using `define()`-based feature flags read
  via `defined()/constant()` checks needs the same subprocess-per-state technique for full
  branch coverage without a mocking extension.

## Connections to Existing Knowledge

- Sibling tasks in the same family already established the "standalone PHPUnit-free test,
  require only the specific file needed, minimal WP stubs" convention (see
  `wordpress-plugin/seo-god/tests/test-869efjugh-wp-unslash.php` and its AGENT_PROGRESS.md
  entries) — this pattern extends that convention to the specific sub-problem of
  immutable-constant-gated behavior, which none of the prior sibling tests needed to solve.

## Actionable Takeaways

- When a task's "Done when" criterion includes proving a debug/feature flag actually toggles
  behavior (not just that the code compiles), and no live environment is available: default to
  subprocess-per-state + source-extraction-via-eval + ini-redirect-and-inspect, rather than
  declaring the toggle behavior unverifiable.
