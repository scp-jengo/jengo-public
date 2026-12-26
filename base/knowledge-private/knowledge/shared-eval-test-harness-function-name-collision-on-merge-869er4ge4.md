---
title: Shared PHP eval-based test harness — function-name collision when merging two sibling PRs' additions
source: task 869er4ge4, PR #1225 (a client Insights, a client-platform)
type: pattern
date_integrated: 2026-08-28
tags: [merge-conflict, php, test-harness, eval, wordpress, a client-platform, review]
relevance_to_jengo: recurring append-only-shared-file merge conflict, but with a new failure surface (function redeclaration) specific to eval-based test harnesses used across several a client-platform locale-fix PRs
---

# Shared eval-based test harness function-name collision on merge

## Core Claims
1. `test_bi_locale_url_harness.php` (a client-platform) is a shared, append-only file: multiple
   sibling PRs fixing the same class of bug (locale-prefix leaking into cached URLs) each append
   their own new test block to it, guaranteeing a textual merge conflict whenever two such PRs are
   in flight at once — the same shape as the already-documented AGENT_PROGRESS.md append-only
   conflict, just in a different file.
2. This harness works by `eval()`-ing function bodies extracted verbatim from real source files
   (`functions.php`, `CleanUrls.php`, `archive-bcc_type.php`'s own closure) via regex, so it can
   assert against shipped code rather than a hand-retyped copy. Every sibling block that needs a
   generic WP stub (`is_wp_error()`, `get_permalink()`, `get_term_link()`) tends to (re)declare it
   locally, since each block was authored independently without knowledge of the other's stubs.
3. Naively resolving the merge by keeping both blocks concatenated is not safe: if one block
   declares a helper function UNCONDITIONALLY at top level (`function is_wp_error($thing) {...}`)
   and another declares the "same" helper CONDITIONALLY (`if (!function_exists(...)) { function
   is_wp_error(...){...} }`), the resulting combined order determines which body wins — and if the
   conditional block also declares a supporting class (`class WP_Error {}`) inside that same `if`,
   an unconditional declaration landing first can suppress the conditional block's class definition
   too, since the guard now sees the function as already existing.
4. `php -l` (lint) does NOT catch this: lint only verifies syntax, not whether two function bodies
   with the same name will both execute — the actual failure mode is either a runtime fatal
   ("Cannot redeclare is_wp_error()") or a silent behavior change (the class never gets defined),
   neither of which shows up without actually *running* the merged harness.

## Key Concepts
- **Append-only shared file**: any file every sibling task in a cluster is expected to extend
  (test harnesses, progress logs, seed/translation tables) — conflicts are guaranteed, not a sign
  of a real logic clash, but each one still needs a correctness check, not just concatenation.
- **Eval-based verbatim extraction harness**: a harness pattern (established by PR #1164, reused
  by #1225, #1226, #869em7xex) that regex-extracts a function/closure body from the real source
  file and `eval()`s it under a test-local name, so the test exercises shipped code. Powerful, but
  fragile to merges because every sibling author reaches for the same handful of stub names.

## Key Relations
- Merge-conflict resolution for this file class REQUIRES actually running the merged harness
  (`php test_bi_locale_url_harness.php`) after resolving conflict markers — not just `php -l` —
  because the failure mode is a runtime declaration collision, invisible to lint.
- The safe fix is to make EVERY stub declaration in the file conditional
  (`if (!function_exists('x')) { function x(...) {...} }`), regardless of which sibling block
  authored it, so declaration order after a merge never matters.

## Implications for Jengo
- When resolving a merge conflict in ANY shared eval-based test harness (this file, or a future
  one following the same pattern), after combining the two blocks textually:
  1. Grep the combined file for every `function <name>(` declaration and check for duplicates.
  2. For any duplicate, make at least one of them conditional (`function_exists()` guard) rather
     than assuming block order alone is safe.
  3. Actually RUN the merged harness and count pass/fail — do not stop at `php -l` clean.
- This generalizes the existing STOWAWAY-SEMANTIC-DUPLICATE / diff3-marker-positioning review
  checks (documented in the review protocol) to a THIRD failure surface: not a silently-shadowed
  DB object, not a misplaced diff3 hunk, but a same-name PHP function/stub whose combined
  declaration order flips behavior or fatals, specific to hand-rolled stub/eval test harnesses.

## Connections to Existing Knowledge
- [[wordpress-locale-url-cached-transient-choke-point-normalization]] — the underlying bug class
  (CACHED-TRANSIENT LOCALE-BAKE-IN) both PRs' test additions were built to cover.
- [[a client-double-locale-prefix-cache-869er3d9a]] — sibling task whose PR #1226 landed on develop
  mid-review and produced the exact merge conflict this doc describes.

## Actionable Takeaways
- Added to review muscle memory: whenever a merge conflict touches a hand-rolled PHP test harness
  with `eval()`-based stub declarations, treat "combine both blocks" as necessary but not
  sufficient — always grep for duplicate `function` names across the combined file and always
  execute the merged file before trusting a green result.
