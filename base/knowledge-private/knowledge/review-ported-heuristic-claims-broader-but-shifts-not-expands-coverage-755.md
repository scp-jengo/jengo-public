# Ported detection heuristic can shift coverage instead of expanding it — verify the claim with a live fixture, not a regex diff alone

**Source:** JengoWork task 755, PR #4 (a WordPress security-scanner plugin), review session, 2026-09-07.

## The pattern

When porting a detection heuristic from one codebase into another (here: a Python
incident-response script's directory-name signature into a WordPress plugin's scanner
class), the port can genuinely be *broader* along one axis (it now fires at nested
depths the original never reached) while silently *losing* coverage at the exact
locations the original was written and field-tested for — because the new code's call
graph never actually visits those locations, even though the matching function itself
is present and correct.

A PR's own description asserting "broader than the original, not weaker" is a claim
about the *call graph*, not just the regex — and it should be checked as such.

## Concrete case

The scanner's directory-name check correctly
reimplements the Python FTP script's `SUSP-DIR` regex logic (hex-named dirs,
campaign-prefixed dirs, `wp-includes88`/`cgi-bin88`). It's wired into
`scan_directory()`, called only against `wp-content/plugins`, `wp-content/mu-plugins`,
`wp-content/themes` (and, in `deep` scans, `wp-includes`/`wp-admin`). `scan_root_files()`
walks the site root's own directory listing but explicitly skips every entry that
`is_dir()` — it never checks directory names at all.

Result: a hex-named directory dropped directly at the **webroot root** or directly under
**`wp-content` itself** is never flagged by any real scan path. Those are exactly the two
depths the original Python script's `SUSP-DIR` check targets
(`len(s)==1` = webroot root, `len(s)==2 and s[0]=="wp-content"` = one level into
wp-content) — the depths the script's own header comment says were field-tested against
a real breach cleanup. The port gained detection of hex-named folders nested *inside*
plugins/mu-plugins/themes (a real, useful addition) but lost the two locations the
original was actually built around, because nothing in the new code's call list ever
passes `ABSPATH` or `WP_CONTENT_DIR` itself to a directory-name check.

## How this was verified (not just reasoned about)

Static reading (grepping `run_full_scan()`'s call list and `scan_root_files()`'s
`if (is_dir($file)) continue;` line) already made the gap plausible, but a throwaway
PHP fixture proved it directly: a scratch directory tree with a hex-named folder at
webroot root, one directly under a fake `wp-content`, and one nested inside
`wp-content/plugins/normal-plugin/`, then Reflection-invoking the scanner's private
`scan_root_files()`/`scan_directory()` methods against it. Result: the nested one was
correctly flagged (`SUSP_DIR`); the webroot-root one was not (confirmed via the actual
method call, not inference); the wp-content-root one is unreachable by construction
(no call site ever targets `WP_CONTENT_DIR` itself).

## Generalized check

Whenever a PR's own description claims a ported/refactored detection mechanism is "a
superset" or "broader, not weaker" than what it replaces, don't just diff the pattern
matcher's logic (regex, signature list) — diff the **call sites**: what did the
*original* actually get invoked against, and does *every one* of those targets still
have a live call path in the new code? A detection function can be textually identical
or even improved and still be structurally unreachable at the locations that mattered
most in the original. A cheap live fixture (create the exact fixture the original
targeted, run the new code's real entry points via Reflection if needed) settles this
in minutes and is much more convincing than re-reading the call graph a second time.

## Where this sits relative to the existing review checklist

Closest sibling: `PATTERN-CONSISTENCY-VS-EXPLICIT-NEW-AC CHECK` (structural consistency
with existing code doesn't prove a named requirement is met) and the
`MODULAR-CHECKER-SHARED-FIELD-UNCONSUMED CHECK` (a computed field with zero consumers).
This case is the mirror image: a *consumer* (the directory-name check) exists and is
correct, but the *producer* side (the code that would call it against the right
targets) doesn't cover the full set the original relied on.
