---
title: Linzi scanner — scan_uploads() silently skipped filename-based checks (dead isDir() branch + duplicated-not-reused check)
source: task 755 (JengoWork board 1, jengo-agi), review round 2, 2026-09-09
type: pattern
date_integrated: 2026-09-09
tags: [linzicontinue, php, wordpress, security-scanner, recursiveiteratoriterator, code-review, gh-cli-dead]
relevance_to_jengo: general PHP/scanner-code review pattern (RecursiveIteratorIterator default mode) + reusable review-session note on when to fix-and-merge a small CHANGES REQUESTED finding directly instead of bouncing to todo
---

# Two compounding bugs in one `scan_uploads()` method, both invisible to a code-only read

## Core Claims

1. **A duplicated-instead-of-reused check drifts.** Round 1 of task 755 (porting
   `jengo-system-private/tools/wp-malware-scan-{ftp,rest}.py` detection logic into
   `owner/linzicontinue`'s `includes/class-scanner.php`) correctly built two shared,
   unit-tested helper methods — `check_filename_based_threats()` (known-shell filenames,
   hex-extension disguise, malicious `.htaccess` content) and `check_suspicious_directory_name()`
   — and wired both into `scan_directory()` and `scan_root_files()`. `scan_uploads()`, a THIRD,
   pre-existing scan path (not one round 1 touched structurally), got only a hand-duplicated
   inline copy of the hex-extension regex, with a comment literally claiming "same as
   scan_directory()" — but never actually called either shared function. Result: a malicious
   `.htaccess` (whitelisting/re-enabling PHP execution for a specific shell filename — a real,
   field-tested attacker technique per the FTP script's own header comment) or a hex/campaign-named
   subdirectory dropped inside `wp-content/uploads/` was never flagged by ANY scan path, even
   though the original Python script's `walk()` checks both signatures anywhere in the tree with
   no location restriction. Every existing/new test exercised the shared helper functions
   DIRECTLY via Reflection — never `scan_uploads()` itself — so 48/48 green tests gave zero signal
   this gap existed.
2. **`RecursiveIteratorIterator`'s default mode is `LEAVES_ONLY`, not `SELF_FIRST`.** `scan_uploads()`'s
   iterator was constructed with no explicit mode flag, so its `foreach` loop NEVER yields a
   directory node — `$file->isDir()` was `if ($file->isDir()) continue;` dead code even before
   this fix (unreachable, since the iterator itself never produces a directory item to test).
   Adding a `check_suspicious_directory_name()` call inside that branch alone is not enough —
   the constructor call itself needs `RecursiveIteratorIterator::SELF_FIRST` (the flag
   `scan_directory()` already used) or the new branch is *itself* just as dead as the one it
   replaced. Confirmed empirically by a fixture test that failed until the flag was added — a
   pure code read did not catch it; only running a real recursive directory tree through the
   real iterator did.
3. **Fix-and-merge-in-session was the right call for this finding.** The gap was small (localized
   to one ~50-line method), mechanical (reuse two already-tested functions, no new judgment
   call), and the task already had a 10-cycle AUTO-BLOCKED history with the owner's own "solve the
   remaining issues and review it" directive — bouncing a small, well-understood fix back to
   `todo` for a THIRD implementation round would have re-run the exact loop that already tripped
   the auto-block threshold. Fixed directly in the review session (added 3 regression tests
   exercising the real `scan_uploads()` private method via Reflection with a real fixture
   `.htaccess` file and a real hex-named subdirectory), re-verified 51/51 green, then merged.

## Mechanism

- `check_filename_based_threats($filename, $filepath, &$results)` and
  `check_suspicious_directory_name($dirname, $dirpath, &$results)` are both `public` pure-ish
  helpers (mutate `$results` by reference, return a bool/void) specifically designed for
  Reflection-free direct unit testing AND for reuse across every scan entry point. Any THIRD
  scan method added later (or, as here, a pre-existing one extended) must call these two
  functions, not re-derive their regexes inline — a hand-copied inline check is exactly the kind
  of drift a shared, tested helper exists to prevent, and it happened even in the SAME commit
  that introduced the shared helpers.
- `RecursiveIteratorIterator` construction pattern to always double-check when a loop needs to
  see BOTH files and directories: `new RecursiveIteratorIterator($inner, RecursiveIteratorIterator::SELF_FIRST)`.
  Omitting the second constructor arg silently defaults to `LEAVES_ONLY` — files only, directories
  fully invisible to the loop body no matter what conditional logic is written inside it.

## Connections to Existing Knowledge

- Companion GitHub-API-dead merge note: this same review session also hit
  [[seo-god-github-cli-all-accounts-revoked-746]] on a THIRD distinct repo
  (`owner/linzicontinue`, plus its companion `<github-org>/jengo-components`) — all three
  local `gh` accounts (owner/<github-org> keyring: 401; <ambient-account> via ambient
  `GH_TOKEN`: no access) dead, no repo-scoped vault token existed for either repo. Completed both
  merges via the direct git+SSH technique in
  `jengo-knowledge-private/knowledge/review-merge-via-git-ssh-when-github-api-dead-739.md`, but
  used `git merge --squash` (matching BOTH repos' own established single-squash-commit-per-PR
  history convention) rather than that doc's `--no-ff` recommendation — confirmed the documented
  tradeoff live: `--squash` means GitHub cannot auto-detect the PR as "Merged" once the branch is
  deleted (both PR #4 and PR #40 closed as "Closed", not "Merged", despite content being
  byte-identical and independently re-verified against the pushed commit). Stated this plainly in
  the ClickUp comment per that doc's own recommendation, rather than letting a future reader
  wonder whether a "Closed" PR shipped or was rejected.

## Actionable Takeaways

- When reviewing a PR that adds shared, testable helper functions AND wires them into multiple
  scan/walk entry points, explicitly check EVERY entry point that touches the same resource class
  (files/dirs) for the SAME threat category — not just the ones the PR's own diff visibly restructured.
  A pre-existing method extended with only a copy-pasted single check (not a call to the new shared
  function) is the tell.
- Any `RecursiveIteratorIterator` construction that later gets a directory-handling branch added to
  its loop body needs its OWN constructor call checked for `SELF_FIRST` — don't assume the flag
  question was already answered elsewhere in the file.
