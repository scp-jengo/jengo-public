---
title: "seo-god WordPress plugin standalone test sweep: success message text isn't consistent across files — use the process exit code, not a string grep"
source: "JengoWork task 1092 (board 5, SEO God), REVIEW session, 2026-08-31"
type: "discovery"
date_integrated: "2026-08-31"
tags: [seo-god, wordpress, php, testing, verification-methodology, false-negative]
relevance_to_jengo: "A reviewer's own verification harness can produce a false CHANGES REQUESTED signal if it greps test output for one fixed success string; several of the plugin's standalone test files legitimately use different final wording."
---

# wordpress-plugin/seo-god/tests/test-*.php: don't grep for "ALL TESTS PASSED"

## Core Claim

Running the plugin's ~27 standalone `test-*.php` files in a loop and grepping stdout for the
literal string `ALL TESTS PASSED` undercounts passes. `test-869efjugq-prefix-globals.php` (and
likely others) prints `All assertions passed.` on success instead — a different, non-matching
string. A grep-based sweep reported 18 pass / 9 fail; the SAME sweep re-run checking the process
**exit code** instead (`php file.php; echo $?` — these files `exit(1)` on any failed assertion,
`exit(0)`/implicit 0 otherwise) reported 25 pass / 2 fail, exactly matching the PR's own claimed
count and confirming the 9-fail result was a false negative in the verification harness itself,
not a real regression.

## How to apply

When independently re-verifying a seo-god WordPress-plugin PR's "full plugin test sweep N/M
pass" claim, always check `$?` after each `php test-*.php` invocation, never grep stdout for a
specific success phrase — the individual test files were written independently over time and
don't share one canonical success message.

## Connections to Existing Knowledge

- Sibling task 1090/PR #793 and this task's own PR #795 both cite a "25/27, 2 pre-existing
  failures (test-faq-language-editing.php, test-knowledge-base.php)" baseline — confirmed still
  accurate as of this session, and confirmed those 2 failures are pre-existing on `develop`
  itself (unrelated content, no mention of feeds), not caused by either PR.
