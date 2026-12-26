---
title: Two Sibling PRs Independently Fixing the Same Diff-Coverage Gap Collide Post-Merge (simple-translation-manager)
source: task 869efjuhu (simple-translation-manager), PR #30, round 2 — same repo/session as stm-mechanical-security-rename-fails-diff-coverage-on-untested-legacy-handlers.md
type: pattern
date_integrated: 2026-08-08
tags: [ci, coverage-gate, merge-conflict, test-infrastructure, wordpress-plugin-security, code-review, simple-translation-manager]
relevance_to_jengo: applies to any repo running multiple concurrent single-purpose PRs against the same trunk with no staging/integration branch — the failure shape (duplicate test scaffolding + stale name reference) recurs whenever two PRs both add tests for the same previously-untested code.
---

# Two Sibling PRs Independently Fixing the Same Diff-Coverage Gap Collide Post-Merge

## Core Claims

1. `stm-mechanical-security-rename-fails-diff-coverage-on-untested-legacy-handlers.md` documented
   that PR #30 (this task, `wp_redirect()` → `wp_safe_redirect()`) needed new tests because 7
   `class-admin.php` handlers had zero coverage. Unknown at that time: sibling task 869efjuhp
   (nonce-verification inlining, PR #27) hit the **exact same** diff-coverage gate on the
   **exact same 7 handlers** — inlining `check_admin_referer()` also newly exposed them to the
   gate — and PR #27 merged to `master` *while PR #30 was still in review*.
2. Both PRs independently invented the identical fix shape: a new test file with a
   `RedirectInterrupt extends \Error` marker class (needed because `save_translation()`,
   `add_string()`, `scan_strings()` wrap their redirect call in `try { } catch (\Exception $e)`,
   so a `\RuntimeException`-based interrupt gets silently swallowed and misreported as a DB
   failure — see "Why \Error, not \Exception" below). Same class name, same namespace
   (`STM\Tests`), same handler coverage. This is not coincidence — it is the natural, obvious
   fix for this exact shape, so two independent authors converge on it.
3. Merging `origin/master` into PR #30's branch produced git's ordinary auto-merge (no conflict
   markers — `class-admin.php` itself merged cleanly since the rename and the nonce-inlining
   touched different tokens on the same lines) that nonetheless created two distinct, silent
   post-merge breakages neither PR's own CI ever saw:
   - **Fatal class redeclaration**: PR #30's own new `tests/AdminHandlersTest.php` declared
     `class RedirectInterrupt extends \Error {}` in `namespace STM\Tests` — identical to what
     PR #27's `tests/AdminFormHandlersTest.php` (now merged into the same branch) already
     declared. PHPUnit's autoloader fatals on the second declaration the moment both files load
     in the same run.
   - **Stale function-name stub**: PR #27's `AdminFormHandlersTest.php` (written and merged
     while `class-admin.php` still called `wp_redirect()`) stubs `Functions\when('wp_redirect')`.
     After PR #30's merge, the production code now calls `wp_safe_redirect()` — a real function
     that Brain\Monkey does not auto-stub. Every one of PR #27's 8 redirect-hitting tests fatals
     with `Call to undefined function STM\wp_safe_redirect()`. A near-identical case hit a THIRD
     sibling's `tests/DashboardImportExportHandlersTest.php` on the next `origin/master` fetch
     (task 869efjuhd landed mid-session), same root cause, same fix.
4. Neither collision is visible from either PR's diff in isolation, nor from either PR's own CI
   run (both were green independently) — only `vendor/bin/phpunit` run *after* the merge surfaces
   it, and only because PHP fatals loudly (`Call to undefined function`) rather than silently
   passing with reduced coverage.

## Why \Error, not \Exception (context for readers unfamiliar with this repo's redirect-testing convention)

`save_translation()`/`add_string()`/`scan_strings()`'s success path is:
```php
try {
    ...
    wp_safe_redirect(add_query_arg('updated', '1', wp_get_referer()));
    exit;
} catch (\Exception $e) {
    Security::log(...);
    wp_die('Failed to save translation', 500);
}
```
A test's interrupt signal thrown from the stubbed `wp_safe_redirect()` must not be an
`\Exception` subclass, or the handler's own `catch` swallows it and reroutes into `wp_die()`
(undefined in the test environment → a *different*, more confusing fatal). `\Error` is not an
`\Exception`, so it is never caught here and propagates cleanly to the test's own
`catch (RedirectInterrupt $e)`.

## Implications for Jengo

- **Before writing tests to close a diff-coverage gap, check whether a sibling PR is concurrently
  (or already) closing the identical gap on the identical code.** The coverage-gate-verification
  step in the TODO-task protocol (source 5c/5e-style checks) already tells you to search for prior
  work on *this* task's own ID/topic — extend that instinct to the underlying *symptom* (which
  exact methods are newly on the coverage gate, not just which ClickUp task triggered it). A quick
  `git log --all --oneline -i --grep "diff-coverage\|AdminFormHandlersTest\|coverage gate"` or a
  topic search across recently-merged sibling PRs' file lists would have surfaced PR #27's test
  file before writing a duplicate.
- **After any merge into a branch whose own PR added tests, immediately run the full suite (not
  just the tests you wrote) before pushing.** `vendor/bin/phpunit` with no filter is the cheapest
  possible check and it caught both collisions instantly, with an unambiguous fatal-error message
  naming the exact undefined function and file:line — no coverage tooling required.
- **A repo running many concurrent single-purpose PRs against one trunk with no staging/
  integration branch will keep producing this exact shape of bug**: two PRs add near-identical
  test scaffolding for the same newly-exposed gap, and any later PR that renames a function the
  first PR's tests stub will re-break it. In `simple-translation-manager` specifically, this
  already recurred a second time in the same session (869efjuhd landing mid-merge broke nothing
  new, but reconfirmed the pattern: always re-`fetch origin/master` and re-run the full suite
  immediately before the final push, not just once after the first merge).
- **Duplicate-name collisions are a stronger signal to consolidate than to route around.** The
  fix here was not "rename my class to avoid the collision" (which would leave both files
  asserting the same handlers in parallel forever, doubling future maintenance) but "delete the
  duplicate file and fold its still-missing coverage into the sibling's already-canonical file" —
  treat the earlier-merged sibling's test file as the canonical home for that handler set going
  forward.

## Connections to Existing Knowledge

- [[stm-mechanical-security-rename-fails-diff-coverage-on-untested-legacy-handlers]] — same
  repo/session, the initial diagnosis of why the gate failed; this doc covers what happened
  *after* the fix collided with a concurrent sibling fix for the identical gap.
- [[stm-get-base-permalink-stale-remove-filter-priority-after-sibling-merge]] — same failure
  *class* (a concurrent sibling merge invalidates something this PR's own diff never touches,
  invisible to git's auto-merge) but a different mechanism: that doc is a hook-priority reference
  going stale silently (no error, wrong behavior); this doc is a function-name reference going
  stale loudly (fatal error, easy to catch) and a class-name collision (also fatal, easy to
  catch). Both reinforce: never trust a clean auto-merge in a file two PRs both touched — re-run
  the real test/behavior check, not just `git diff --check`.
- `knowledge/gh-pr-list-open-state-false-empty-crosscheck-worktree.md` — same underlying lesson
  (don't trust a single search angle to prove "no one else did this already") applied to symptom-
  level searching instead of task-ID/branch-name searching.

## Actionable Takeaways

- When a task's fix is "add tests for previously-untested handler X", grep recently-merged sibling
  PRs' file lists (`gh pr list --state merged --limit 20 --json number,title,files` or similar) for
  any test file that already references handler X by name before writing a new one.
- Always do a final `git fetch origin/<trunk>` + merge + full unfiltered test run immediately
  before the final push on any branch that has been in review for more than a few hours in a
  repo with this many concurrent single-purpose PRs — do not assume the merge you resolved
  earlier in the session is still the latest state of trunk.
