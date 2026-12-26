---
title: An "add ABSPATH guard" task's own file list can undercount what Plugin Check actually needs — a repo-wide scan is the only way to satisfy the Done-when criterion
source: task 869efjugf (seo-god, missing_direct_file_access_protection)
type: pattern
date_integrated: 2026-08-08
tags: [wordpress, php, security, plugin-check, abspath, task-scoping]
relevance_to_jengo: every future missing_direct_file_access_protection / "add ABSPATH guard" ClickUp task, across seo-god, simple-translation-manager, visit-platform, a client-platform WP sync, art-revisionist — any WP plugin repo in the ecosystem
update_2026-08-08b: the PR (#654) built from this doc's own scan method still missed 2 files — see "Known Gap in Step 2's Grep" below, added during code review of that PR
---

# ABSPATH-guard task descriptions undercount the real Plugin Check scope

## Core Claims

1. ClickUp tasks for `missing_direct_file_access_protection` typically name only the
   files Plugin Check happened to surface in one run (often just the ERROR-level ones,
   e.g. two template files) plus a rough headcount for a secondary category ("9 test
   files"). Both the named list and the headcount can be stale or incomplete relative
   to the actual repo state by the time the task is worked.
2. On task 869efjugf, the description named 2 templates as ERROR and said "9 test
   files in tests/ and includes/tests/ are missing this guard." A full repo-wide
   `grep -L ABSPATH **/*.php` scan found: the 2 named templates (correct), only 11
   test files genuinely missing protection (not 9 — 4 of the 15 total test files
   already had a proper guard, undercounted because the task's headcount didn't
   distinguish "contains the string ABSPATH" from "has a real exit-based guard"), and
   **12 additional `includes/**/*.php` production classes never mentioned in the
   description at all** (`class-credentials-api.php`, both proxy-API classes, all 5
   `includes/optimizer/*.php` classes, and 4 `includes/sync/*.php` classes).
3. The task's own Done-when criterion ("Plugin Check reports no
   missing_direct_file_access_protection errors") is scope-defining, not the
   enumerated file list — the file list is illustrative/stale, the Done-when is
   authoritative. Fixing only the named files would have left the task's actual
   acceptance criterion unmet.
4. A naive `grep -l ABSPATH file.php` is NOT sufficient to classify a file as "already
   protected" — some files (self-bootstrapping CLI test harnesses) contain the string
   `ABSPATH` only because they `define()` it themselves for standalone execution, with
   no actual `exit`/`die` guard protecting them. Classify by presence of an
   `exit`/`die` guard, not by string presence.

## Architecture / Mechanism

Detection sequence that worked:
```bash
# 1. Enumerate ALL php files in the plugin (not just the ones named in the task)
find . -iname "*.php" | grep -v node_modules

# 2. Grep each for the ABSPATH string (fast first pass)
for f in $(find . -iname "*.php" | grep -v node_modules); do
  grep -q "ABSPATH" "$f" || echo "MISSING: $f"
done

# 3. Manually classify every file that DID match — is it a real exit-guard, or just a
#    self-define for standalone execution? (grep -n -A2 "ABSPATH" each match and read it)
```
Step 3 is where the task's own "9 test files" headcount and my first pass both went
wrong independently — string presence alone is not a reliable classifier either
direction (files can wrongly count as "protected" when they only self-define, or
wrongly count as "already covered" by a stale headcount).

One exception file exists in every WP plugin: `uninstall.php` correctly uses
`if ( ! defined( 'WP_UNINSTALL_PLUGIN' ) ) exit;` instead of `ABSPATH` — that's the
WordPress-standard, Plugin-Check-accepted guard for that specific file. Don't "fix"
it to use ABSPATH; leave it as-is.

## Known Gap in Step 2's Grep (found on code review of the PR this doc's method produced)

Step 2 above (`grep -q "ABSPATH" "$f"`) has a real false-negative mode that survived
Step 3's manual classification pass on the very PR this doc's method built (#654,
reviewed same day): a file that never has a top-of-file guard at all can still contain
the literal string `ABSPATH` later in the file as a path-construction prefix —
`require_once(ABSPATH . 'wp-admin/includes/media.php')`,
`require_once ABSPATH . 'wp-includes/rest-api/endpoints/...'` — which makes the naive
grep match and the file gets silently skipped, never even reaching the "manually
classify every match" step, because Step 2 already treated the match as evidence a
guard exists.

Two real production files hit this exact trap in seo-god:
`wordpress-plugin/seo-god/includes/sync/class-seo-god-api.php` and
`wordpress-plugin/seo-god/includes/sync/class-wp-rest-proxy.php` — both `require_once`'d
directly from `seo-god.php` (shipped, live, URL-reachable), both use `ABSPATH` only as a
path prefix deep in a method body, neither has any `if ( ! defined( 'ABSPATH' ) )` guard
anywhere. They were the only 2 files in the whole plugin tree still missing the guard
after PR #654 merged, out of 25 sibling files the same PR correctly fixed elsewhere.

**Fix to the detection sequence:** replace Step 2's `grep -q "ABSPATH"` with a check for
the actual guard idiom, not the bare string:
```bash
grep -qE "if\s*\(\s*!\s*defined\s*\(\s*'ABSPATH'\s*\)\s*\)|WP_UNINSTALL_PLUGIN" "$f" || echo "MISSING: $f"
```
This was the exact command that surfaced both files in review — zero false negatives
against the same repo the flawed `grep -q "ABSPATH"` had just cleared.

## Implications for Jengo

- For any future `missing_direct_file_access_protection` task, treat the task's file
  list as a starting hint, not the scope boundary. Always run the repo-wide scan
  (step 1-3 above) before touching anything, and diff the result against what the
  task named — file the delta as "found N additional files during a repo-wide scan"
  in the PR/ClickUp comment rather than silently expanding scope without
  acknowledgment.
- When the delta includes production `includes/**/*.php` classes with no test
  coverage at all, the risk of the guard breaking something is near-zero (a class
  file's own guard only fires on literal direct-HTTP-access to that file, which
  should never happen for a class meant to be `require`'d by the plugin bootstrap) —
  low-risk, high-value additions, safe to fold into the same PR rather than filing a
  separate follow-up task.

## Connections to Existing Knowledge

- `self-bootstrapping-cli-test-abspath-guard-as-noop-after-self-define.md` (869efjuj9)
  — the placement technique used here for the 11 self-bootstrapping test files (no-op
  guard right after each file's own `define('ABSPATH', ...)`), re-confirmed working:
  ran all 11 standalone harnesses after the fix, 10/11 passed unchanged (1 pre-existing,
  unrelated failure reproduced identically on unmodified `develop`).
- `php-namespace-must-precede-abspath-guard-placement.md` (869efjuhb) — same rule
  family; not triggered this session (no namespaced files in seo-god's plugin).
- `abspath-guard-silent-exit-breaks-standalone-test-harness.md` (869efjuhx) — the
  inverse trap (writing a NEW verification script against an already-guarded file);
  not hit this session since verification reused the plugin's own existing test
  harnesses rather than writing new ones.
- `wp-abspath-guard-verify-via-direct-cli-execution.md` (869ecnnye) — the live-fire
  verification technique (confirm the guard actually blocks a bare request); not
  performed this session (no live WP environment available), flagged for human QA
  instead, consistent with that doc's own verification bar.

## Actionable Takeaways

- Before closing ANY "add ABSPATH guard" / Plugin Check direct-file-access task: run
  the 3-step repo-wide scan regardless of how detailed the task's own file list looks.
  Task descriptions in this family are reliably stale or incomplete headcounts, not
  exhaustive specs.
- Classify every `ABSPATH`-containing match by guard type (real exit-guard vs.
  self-define-for-standalone-execution) before deciding a file needs no change.
- Never touch `uninstall.php`'s `WP_UNINSTALL_PLUGIN` guard — it's already correct and
  Plugin Check doesn't flag it.
