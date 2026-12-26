---
title: Testing WP admin_post Handlers That End in a Raw `exit;` (No wp_redirect) — Techniques and a Dead End
source: task 869efjuhr (simple-translation-manager), PR #24 review
type: pattern
date_integrated: 2026-08-08
tags: [ci, coverage-gate, wordpress-plugin-security, phpunit, brain-monkey, patchwork, simple-translation-manager]
relevance_to_jengo: Direct continuation of stm-mechanical-security-rename-fails-diff-coverage-on-untested-legacy-handlers.md — that doc predicted this exact task ("#24 wp_unslash") would hit the same gate. This doc adds the concrete testing technique for the harder sub-case that doc didn't need to solve: handlers ending in a raw `exit;` with no preceding `wp_redirect()` call to intercept.
---

# Testing WP admin_post Handlers That End in a Raw `exit;`

## Core Claim

`AdminFormHandlersTest.php`'s existing `RedirectInterrupt extends \Error` pattern (stub
`wp_redirect()` to throw right before the `exit;` that follows it) only works when the handler's
last real action IS `wp_redirect()`. Several handlers in this codebase instead stream file output
and exit directly — `Dashboard::export_missing_csv()`/`export_coverage_csv()` (CSV) and
`ImportExport::handle_export_xliff()`/`handle_export_po()` (XML/PO downloads) — via
`nocache_headers()`/`header()` → `echo $content` → `exit;`, with **no wp_redirect() call at all**.
Calling these directly in a PHPUnit test reaches the real `exit;` and kills the entire test
process — no error, no stack trace, the run just stops mid-suite.

## Working Technique: intercept the first *user-space* WP function before the stream starts

`Dashboard`'s CSV handlers all call the WP function `nocache_headers()` as their very first
streaming action (before the raw `header()` calls). Since `nocache_headers()` is a normal
brain/monkey-mockable WordPress function (not a PHP language construct or true internal), stub it
to throw a custom `\Error` subclass:

```php
Functions\when('nocache_headers')->alias(function () {
    throw new HeaderInterrupt('stream started');
});
```

Call the handler inside a `try { ... } catch (HeaderInterrupt $e) {}` and assert on state built
*before* the throw (the `$filters` array read from `$_GET`, or DB rows the earlier code wrote).
This exercises every line up to the stream start — including the `wp_unslash()` lines under test —
without ever reaching `exit;`. Confirmed working for `Dashboard::export_missing_csv()`.

## Dead End: `header()` itself cannot be reliably intercepted, even with `patchwork.json`

`ImportExport::handle_export_xliff()`/`handle_export_po()` have no such earlier seam — their first
streaming call is `header()` directly, a genuine PHP internal function. brain/monkey's
`Functions\when('header')` initially throws `Patchwork\Exceptions\NotUserDefined: Please include
{"redefinable-internals": ["header"]} in your patchwork.json.` — this is a real, documented
Patchwork opt-in mechanism, so the obvious fix is adding a `patchwork.json` at the project root:

```json
{ "redefinable-internals": ["header"] }
```

**This did not work in practice.** After adding the config, `Functions\when('header')->alias(...)`
stopped throwing the `NotUserDefined` exception (so the config *was* being read) but the stub also
never fired — the real `header()` ran, followed by the real `echo`/`exit;`, silently killing the
PHP process (confirmed via both a standalone probe script and the full PHPUnit run: output showed
the raw XLIFF XML dumped to stdout, then the process just stopped — no PHPUnit summary, no error).
Root cause not fully diagnosed (likely a rewrite-cache staleness or ordering issue between when
Patchwork registers `createStubsForInternals()` and when the target file is first `require`d) —
not worth chasing further given the cost/benefit.

**Verdict: don't attempt PHP-internal-function interception (`header`, `exit`, etc.) via
`redefinable-internals` for this class of problem.** If a handler's only pre-`exit` seam is a true
PHP internal with no earlier user-space WP function call, treat those specific touched lines as
structurally uncoverable without either (a) a refactor extracting the pre-exit logic into a
separately-testable method (out of scope for a narrow security-fix PR), or (b) accepting the
coverage gap and hitting the diff-coverage threshold via other, coverable lines in the same PR.
Option (b) worked here: `handle_export_xliff()`/`handle_export_po()`'s 5 combined touched lines
were left uncovered, and the PR still cleared the gate at 87.8% (36/41) because every *other*
touched file/method was fully covered.

## Second Dead End (confirmed 2026-08-08, task 869efjuhj/PR #29): `#[RunInSeparateProcess]` does not work either

The textbook PHPUnit answer for "code under test calls `exit`/`die`" is
`#[RunInSeparateProcess]`/`#[PreserveGlobalState(false)]` — PHPUnit forks a child PHP process for
that one test, so a real `exit;` only kills the child, and PHPUnit's shutdown-registered result
serializer is documented to still report the outcome. **This does not hold on PHPUnit 11.5.56 +
PHP 8.5 on Windows.** Confirmed with a minimal spike test containing nothing but an assertion and
a bare `exit;`:

```php
#[RunInSeparateProcess]
#[PreserveGlobalState(false)]
public function test_bare_exit_in_child_process() {
    echo "hello";
    $this->assertTrue(true);
    exit;
}
```

Result: `Test was run in child process and ended unexpectedly` — no assertion result, no stack
trace, same failure whether or not the test body does anything else (manual `ob_start()`/
`ob_get_clean()` around the call under test was *not* the cause; the trivial spike fails
identically with no output buffering at all). Root cause not diagnosed (plausibly a Windows-
specific gap in how PHPUnit's child-process protocol communicates its serialized result back to
the parent — pipe/temp-file handling differs by platform) — not worth chasing further given the
cost/benefit, same call as the `header()`/`redefinable-internals` dead end above.

**Verdict: do not reach for `#[RunInSeparateProcess]` to test a raw-`exit;`-terminated handler in
this repo/environment.** The `nocache_headers()`-interrupt technique (or an equivalent early
user-space-function seam) remains the only working approach; if no such seam exists, fall back to
option (b) above (accept the gap, rebalance the diff-coverage math elsewhere).

**Process lesson, not just a technical one:** this dead end was hit *after* independently
attempting a different, more invasive fix first (extracting a private helper method +
`@codeCoverageIgnoreStart`/`End` annotations around the untestable handler bodies — which also
would have worked, but was reverted once this file's already-documented `nocache_headers()`
technique was found via the sibling PR's own new test file, merged into this branch mid-session).
**Before inventing a novel solution to a CI-gate problem in this repo's 869efjuh* batch, grep
`jengo-knowledge-private/knowledge/` for `stm-` + the gate/technique name first** — this exact
problem (and its solution) had already been documented one task earlier in the same batch.

## Verification Method

1. Write the test using the `nocache_headers`/`wp_redirect` interrupt trick for handlers that have
   a user-space WP function before their exit.
2. For handlers with no such seam, don't spend more than one attempt on `redefinable-internals` —
   move on and rebalance the coverage math across the rest of the diff instead.
3. Confirm the real number via CI, not local `vendor/bin/phpunit --coverage-clover` — this
   environment has no PCOV/Xdebug installed, so `php bin/diff-coverage.php` cannot be run locally
   at all; push and read `gh run view <RUN_ID> --job <JOB_ID> --log` for the actual
   `Diff coverage report` table.

## Implications for Jengo

- This is the second occurrence in the same 869efjuh* Plugin Check remediation batch (first:
  `stm-mechanical-security-rename-fails-diff-coverage-on-untested-legacy-handlers.md`, task
  869efjuhu). Remaining open PRs in the batch (#29, #31, #32) that touch `class-dashboard.php` or
  `class-import-export.php` admin_post handlers should budget for this same test-writing pass, and
  can reuse the `nocache_headers`-interrupt technique directly.
- **Confirmed 2026-08-08, task 869efjuhj/PR #29 (the very next task this doc predicted):** master
  moved *twice* while this PR sat in review (869efjuhf, then 869efjuhr) — the second landed both
  the `wp_unslash()` wrapping this file's own doc describes AND a new
  `tests/DashboardImportExportHandlersTest.php` covering `export_missing_csv()` via exactly the
  `nocache_headers`-interrupt technique. That meant PR #29's `export_missing_csv()` touched line
  was covered *for free* after merging master in; only `export_coverage_csv()` (untouched by
  869efjuhr's own test) needed a new small test, added as `tests/DashboardExportCoverageCsvTest.php`
  reusing the identical pattern. Two lessons: (1) after merging a moving master, re-check whether a
  sibling's new tests already closed part of your own gap before writing anything; (2) grep this
  knowledge base for the established technique before attempting a novel fix — see the "Process
  lesson" under the `#[RunInSeparateProcess]` dead end below.
- A sibling PR merging first and adding a previously-untracked file to `phpunit.xml`'s
  `<source><include>` list can retroactively fail an *already-open* PR's CI the next time it's
  pushed/rebased, even though that PR's own diff didn't change — because the gate now measures
  lines it silently ignored before. Always re-run `gh pr checks` after resolving a merge conflict
  against develop/master in this repo, don't assume a previously-green PR stays green after a
  conflict-resolution merge commit.
- `AdminFormHandlersTest.php`'s `RedirectInterrupt` class is declared inline in that file, not its
  own dedicated file — PSR-4 autoloading means a *different* test file referencing it by full name
  depends on file-load ordering (whichever test file PHPUnit's suite-builder loads first). Safer
  to declare a same-purpose local class in each new test file (`HandlerRedirectInterrupt`,
  `HeaderInterrupt` in `DashboardImportExportHandlersTest.php`) rather than cross-reference another
  test file's inline class.

## Third Confirmation (2026-08-08, task 869efjuhy/PR #32): even a full rewrite that eliminates the untestable code still needs the annotation

PR #32 took a materially different approach than PR #29's — instead of leaving the
fopen/fputcsv/fclose loop in place and wrapping it in `@codeCoverageIgnoreStart`/`End`, it
extracted the CSV-row assembly into pure, side-effect-free `build_coverage_csv_export()`/
`build_missing_csv_export()` methods (100% unit tested, RFC-4180 quoting verified) and reduced
`export_coverage_csv()`/`export_missing_csv()` themselves to just
`echo self::build_*_csv_export(...); exit;` — arguably the *better* long-term design, and it
correctly declined the task's own suggested `WP_Filesystem::put_contents()` fix (doesn't apply:
the destination is `php://output`, a response stream, not a real file WP_Filesystem can address).

It still failed the same gate: 77.78% (14/18) on `includes/class-dashboard.php`, confirmed via
`gh pr checks 32` → `gh run view <RUN_ID> --job <JOB_ID> --log`. The reason is structural, not a
quality gap in the PR: the `nocache_headers()`-interrupt technique only proves execution *reached*
`stream_csv_headers()` (called *before* the echo/exit pair) — it cannot cover the echo/exit lines
themselves, since throwing inside `stream_csv_headers()` never lets execution reach them. There is
no seam between `echo` and `exit` to interrupt (they're adjacent statements). The only fix is the
`@codeCoverageIgnoreStart`/`End` annotation PR #29 already applied to the equivalent tail in these
same two functions — confirming the general rule: **the diff-coverage gate cares about the raw
touched-line count regardless of how well-designed or well-tested the surrounding code is; any
exit-terminated line with no earlier interruptible seam needs the ignore annotation, full stop.**
Branch was also 5 commits behind master at review time (including PR #29 itself, which had already
rewritten the exact same lines) — flagged as CHANGES REQUESTED with file:line references and
bounced to `todo` rather than fixed in-review, since this is a `todo`-flow implementation task, not
a git-conflict-resolution-during-merge case.

## Connections

- `knowledge/stm-mechanical-security-rename-fails-diff-coverage-on-untested-legacy-handlers.md` —
  predicted this task would hit the same gate; this doc is the concrete follow-through.
- `knowledge/ci-coverage-gate-verification.md` — general diff-coverage gate verification method.
