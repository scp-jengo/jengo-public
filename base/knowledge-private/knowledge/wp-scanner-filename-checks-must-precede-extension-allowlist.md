---
title: WordPress file-scanner filename checks must run before the extension allowlist
source: JengoWork task 755 (port jengo-wp-scanner signatures into owner/linzicontinue)
type: pattern
date_integrated: 2026-09-07
tags: [wordpress, security, malware-scanner, php, testing]
relevance_to_jengo: Linzi (owner/linzicontinue) is Jengo's own deployed WordPress
  security plugin across managed sites; this gap class recurs any time a file scanner is
  extended with new signatures.
---

# WordPress file-scanner filename checks must run before the extension allowlist

## Core Claims

1. A file-scanner architecture that filters `foreach ($files as $file) { if
   (!in_array($ext, $allowlist)) continue; ... }` structurally cannot see any file an
   attacker deliberately misnamed to dodge that exact filter — hex-extension disguise
   (`shell.php4a9f`), a dotfile with no extension at all (`.htaccess`), or a filename
   that only matters by NAME (`c99.php`, `wso.php`) rather than by content signature.
2. `owner/linzicontinue`'s `Linzi_Scanner::scan_directory()` had exactly this
   gap: its `$extensions` allowlist (`php`, `phtml`, `php3`... ) ran BEFORE any
   content or filename check, so a hex-extension file or `.htaccess` never reached
   signature scanning at all, regardless of content.
3. `scan_root_files()` had a stricter version of the same bug: it used
   `glob(ABSPATH . '*.php')`, which — unlike a `RecursiveDirectoryIterator` extension
   filter — can't even enumerate a non-`.php`-suffixed filename in the first place.
   Switching to `scandir()` was required, not just reordering checks.
4. Fix pattern: extract filename-only checks (shell-name regex, hex-extension regex,
   `.htaccess`-content regex) into a helper that runs against every filesystem entry
   BEFORE the extension allowlist, and have it `return true`/short-circuit so the
   caller `continue`s without falling through to the (now redundant) allowlist-gated
   content-signature path.

## Key Concepts

- **Extension allowlist bypass**: any scanner keyed on `pathinfo()`/`getExtension()`
  is vulnerable to a filename engineered so the "extension" isn't in the allowlist,
  even though the file is still directly executable by the web server (Apache's
  `AddHandler`/`AddType` can execute `.php4a9f` if misconfigured, or the file is
  simply reachable and re-included by other planted code).
- **Filename-only signature**: a detection rule that matches on the bare filename
  (`c99.php`, `wso.php`) rather than file content — necessary because a sufficiently
  obfuscated/packed shell can defeat every content regex while its filename (chosen
  from a small, well-known set of shell-kit names) stays a strong signal on its own.

## Architecture / Mechanism

Two standalone Python incident-response scripts
(`jengo-system-private/tools/wp-malware-scan-{ftp,rest}.py`, field-tested on real
the hosting provider/the hosting provider breach cleanups) already carried these checks. Porting them into the
long-lived plugin exposed that a scanner's checks need an explicit ordering
contract — filename-only checks first, extension-gated content checks second — not
just "more signatures added to the same list."

## Implications for Jengo

Any time Jengo extends a file/malware scanner (Linzi, or a future one) with a new
signature, first ask: does this signature depend only on content (safe to add to the
existing signature array), or does it depend on filename/extension/pathname (must run
BEFORE any extension filter, not alongside the content-signature loop)? Confusing the
two silently ships a signature that never fires.

## Connections to Existing Knowledge

- `jengo-knowledge-private/operations/wordpress-malware-incident-response.md` (the
  playbook both Python scripts reference)
- CLAUDE.md's `headless-verify-wordpress-plugin-uistrings-stub-harness` pattern family
  (stub ~15 WP core functions, `require` the real class file) — same technique, applied
  here without PHPUnit: a plain PHP script (`tests/test-scanner-signatures.php`,
  runnable via `php tests/test-scanner-signatures.php`, no Composer) stubbing only the
  ~5 WP HTTP functions (`wp_remote_get`, `is_wp_error`, `wp_remote_retrieve_response_code`,
  `wp_remote_retrieve_body`, `home_url`) needed to exercise the new self-probe/
  homepage-scan methods end-to-end, plus direct calls against filename/directory-name
  helper methods (made `public` specifically so they're testable without Reflection)
  for the pure-regex checks. Reusable pattern for any WP plugin repo with no test
  framework at all: keep the new logic as small, public, side-effect-free methods
  (or pure evaluator + thin WP-calling wrapper, as done here for the self-probe and
  homepage-scan checks) and write one dependency-free assertion script.

## Actionable Takeaways

- When porting or adding a new malware/security-scanner signature, classify it
  content-vs-filename-vs-pathname FIRST, before deciding where in the code it goes.
- For a WP plugin repo with zero test infrastructure, a dependency-free `php
  script.php` assertion runner (stub only the handful of WP functions actually
  called, `require` the real file, exit 1 on any failure) is enough to satisfy a real
  verification gate — don't skip testing just because there's no PHPUnit/Composer setup.

## Update 2026-09-09 — round 2: a recursive scanner never covers the container/root it recurses FROM, only what it recurses INTO

CHANGES REQUESTED on PR #4 (commit c5bd7f4) found a sibling gap to the filename-
vs-extension one above, same root cause shape: a check exists and is correctly
written, but the code path that would reach it was never wired for two specific
locations.

`check_suspicious_directory_name()` was only ever called from inside
`scan_directory()`. `run_full_scan()` points `scan_directory()` at
`wp-content/plugins`, `wp-content/mu-plugins` and `wp-content/themes` — three
NAMED subdirectories — never at `wp-content` itself, and never at the site root
(`ABSPATH`). Separately, `scan_root_files()` (which DOES walk `ABSPATH`'s own
entries) explicitly skipped every directory via `if (is_dir($file)) continue;`.
Net effect: a hex-named/campaign-named directory dropped directly at the
webroot root, or directly under `wp-content` (not nested inside one of the
three named subtrees), was invisible to every real scan path — exactly the two
locations the original FTP script's own SUSP-DIR check targets (it only fires
at webroot-root or wp-content-root depth, by design, since that script walks a
flat site tree rather than three named subtrees).

**General pattern:** when a recursive walk is parameterized by "which
subdirectories to point it at" (`scan_directory($this_one)`,
`scan_directory($that_one)`, ...), the recursion covers everything INSIDE each
named target, but nothing at the ANCHOR level itself — the container one level
above every named target (`wp-content`), and the root the whole tree hangs off
(`ABSPATH`), are structurally never walked unless something explicitly does
so. This is invisible from reading `scan_directory()` alone (it's written
correctly); it only shows up by reading the CALL SITES and asking "what
depths do these calls, collectively, actually reach?" A code reviewer who
diffs new regexes against the source script's regexes (as the round-1 review
did, correctly) can still miss this, because the regex is identical — the gap
is in reachability, not detection logic.

**Fix pattern:** add an explicit pass over the anchor's own direct children
wherever a scanner is "pointed at" named subdirectories rather than walking
its whole domain: here, `scan_root_files()` now checks root-level directory
names before skipping them, and a new `scan_content_root_directories()`
(`scandir(WP_CONTENT_DIR)`, one level, not recursive) covers wp-content's own
children. Both reuse the same `check_suspicious_directory_name()` — the fix is
purely about reachability, the detection logic itself needed zero changes.

**Test-fixture gotcha this surfaced:** `check_suspicious_directory_name()`'s
own-plugin exclusion (`strpos($path, 'linzicontinue') === false`) is a
substring match against the FULL path, not just a directory-name component.
A test fixture that sets `define('ABSPATH', __DIR__ . '/fixtures/')` inside a
task-numbered worktree checkout (`linzicontinue-755`) silently fails every
assertion that exercises this path, because the checkout's OWN directory name
already contains the substring `linzicontinue` — the exclusion fires on
every fixture file before the directory-name check ever runs, with zero error
(the test just reports 0 threats found, indistinguishable from "the fix
doesn't work"). This is a general trap for any repo whose own-name exclusion
check is a bare substring match and whose worktree naming convention is
`<repo>-<taskId>`: point filesystem-based test fixtures at a path OUTSIDE the
checkout (e.g. `sys_get_temp_dir() . '/test-abspath-' . getmypid()`) whenever
the code under test has a self-referential path exclusion, rather than
`__DIR__`-relative.

## Connections to Existing Knowledge (round 2 addition)

- `jengo-knowledge-private/knowledge/watchdog-auto-block-marker-mismatch.md`
  (2026-09-09 update) — this same task's [AUTO-BLOCKED] status was resolved via
  a plain human continuation instruction ("solve the remaining issues and
  review it") rather than a retrospective "work already followed the
  override" comment; documented there as a HUMAN-OVERRIDE EXCEPTION nuance,
  cross-referenced here since it's the reason round 2 of this same PR ran at
  all instead of staying silently blocked.
