---
title: Mechanical WP Security Rename Fails Diff-Coverage Gate on Untested Legacy Handlers (simple-translation-manager)
source: task 869efjuhu (simple-translation-manager), PR #30 review
type: pattern
date_integrated: 2026-08-08
tags: [ci, coverage-gate, wordpress-plugin-security, code-review, simple-translation-manager]
relevance_to_jengo: This repo's Plugin-Check remediation batch (869efjuh* tasks) repeatedly touches admin_post handlers with zero dedicated test coverage. Every PR in the batch must budget for adding tests, not just making the sniff-flagged edit.
---

# Mechanical WP Security Rename Fails Diff-Coverage Gate on Untested Legacy Handlers

## Core Claim

A behaviorally-correct, mechanical 1:1 function rename (`wp_redirect()` → `wp_safe_redirect()`
across 16 call sites) can still fail this repo's required CI gate, because the gate measures
**diff coverage** (% of touched lines executed by tests), and most of the touched lines sit in
`class-admin.php` `admin_post_*` handler methods that have **no dedicated test calling them at
all** — only `toggle_language_active()` had a test (`tests/LanguagesScreenTest.php`). Result:
1/15 touched lines covered (6.67%) against an 80% gate → real, correctly-functioning CI failure.

The PR author's own claim "full PHPUnit suite passes (109/109)" was true and irrelevant — the
gate is a separate required job step (`bin/diff-coverage.php`) that runs after PHPUnit and reads
the Clover XML for exactly the git-diff-added lines, independent of overall suite pass/fail.

## Verification Method (cheap, no local checkout needed for the diagnosis)

1. `gh pr checks <N>` → if "PHP unit tests" shows `fail`, don't stop at "tests pass" claims in
   the PR body — get the actual failing step:
   `gh run view <RUN_ID> --job <JOB_ID> --log-failed`
2. The diff-coverage script prints an exact per-file table (`file  N/M (P%)`) — this alone tells
   you which lines are the gap without cloning anything.
3. To find *why* those lines are uncovered: `grep -rn "ClassName::" tests/` — cross-reference
   which methods actually have a test calling them. In this repo, only handlers referenced by
   name in a test file are exercised; PHPUnit's overall pass count says nothing about per-method
   coverage.
4. Confirm this is the established bar, not a fluke: check sibling merged PRs' CI
   (`gh pr view <N> --json statusCheckRollup`). All three prior merged security-fix PRs in this
   batch (#22, #25, #27) passed this same "PHP unit tests" job including the diff-coverage step.

## Why This Differs From the Existing `ci-coverage-gate-verification.md` Pattern

That doc covers gates that are **broken** (bash pipefail swallowing the real number) or
**self-relaxed** (thresholds quietly lowered in config) — the gate lies about what it measured.
Here the gate is fully correct and working as designed; it is exposing genuine, pre-existing
test-coverage debt in legacy `admin_post` handlers that a routine sniff-driven rename PR happens
to touch. The fix is not "fix the gate" — it's "add the missing tests," following the existing
`stubRedirectToThrow()` pattern already present for the one covered handler.

## Implications for Jengo

- This repo (`simple-translation-manager`) has several more PRs in the same 869efjuh* Plugin
  Check remediation batch still open (#23 localhost URLs, #24 wp_unslash, #26 wp_parse_url, #29
  gmdate, #31 escape-unescaped-output, #32 WP_Filesystem). Any of these touching `class-admin.php`,
  `class-import-export.php`, or `class-dashboard.php` admin_post/handler methods should be
  checked against this same diff-coverage gate before assuming "PHPUnit passes" = mergeable.
- When reviewing (or implementing) a mechanical/security-sniff-driven PR in this repo, run
  `gh pr checks` first — don't infer CI health from the implementer's own "N/N tests pass" line
  in the PR body or ClickUp comment, since that number is suite-wide, not diff-scoped.
- The fix cost scales with how many *previously-untested* methods a PR's mechanical change
  happens to touch — a PR touching only already-tested code (like `toggle_language_active`)
  clears the gate for free; one touching 7 untested handlers needs 7 new small tests.

## Connections

- `knowledge/ci-coverage-gate-verification.md` — the inverse failure mode (gate broken or
  self-relaxed, not genuinely met).
- insights.jsonl entry for task 869efjuhp/PR #27 — same repo, same diff-coverage gate caught a
  similar coverage gap on the nonce-verification inlining PR, resolved by adding tests same-session.
- `knowledge/stm-testing-raw-exit-handlers-header-interception-dead-end.md` — confirmed recurrence
  on task 869efjuhr/PR #24 (predicted by this doc's own "still open" list), with the concrete
  testing technique for handlers that end in a raw `exit;` with no `wp_redirect()` to intercept.
