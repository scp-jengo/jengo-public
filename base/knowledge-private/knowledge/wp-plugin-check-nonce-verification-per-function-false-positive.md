---
title: WordPress Plugin Check NonceVerification — per-function false positives and the dead-code trap
source: task 869efjugk (seo-god WordPress plugin), PR #656; task 869efjuhp (simple-translation-manager), PR #27
type: pattern
date_integrated: 2026-08-08
tags: [wordpress, phpcs, plugin-check, security, nonce, seo-god, simple-translation-manager]
relevance_to_jengo: recurring task class across multiple WordPress-plugin repos — this repo has an
  ongoing series of Plugin Check remediation tickets (869efjug6/b/f/h/n/x, 869efjuh5/h7, and this
  one); simple-translation-manager independently hit the same sniff-blindness family via a
  different mechanism (wrapper method, not call-graph). Any future WP-plugin nonce ticket in
  either repo (or a new one) should read this doc first.
---

# WordPress Plugin Check NonceVerification — per-function false positives and the dead-code trap

## Core Claims

1. Plugin Check's `WordPress.Security.NonceVerification.Missing`/`.Recommended` sniffs analyze
   **one function/method at a time** — they do not trace the call graph. A private helper that
   reads `$_POST`/`$_GET` directly gets flagged even when its only caller already verified the
   nonce before calling it.
2. Not every flagged `$_POST`/`$_GET` read is missing a nonce check for a *reachable* code path —
   it can be genuinely dead code whose calling hook was already disabled/commented out. In that
   case the correct fix is deletion, not adding a nonce check to code that never runs.
3. Task descriptions that cite exact line numbers for Plugin Check warnings drift out of date
   fast in an actively-worked repo (sibling PRs shift line numbers by single-digit amounts within
   days) — always re-run the sniff against the current file before trusting the cited numbers.
4. **The sniff is syntactic pattern-matching, not semantic analysis — it doesn't even trace
   within a single function if the nonce check is one level of indirection away.** Confirmed on
   simple-translation-manager (task 869efjuhp, PR #27): every flagged handler already called a
   shared `Security::verify_admin_action($nonce_name)` static helper, which itself called
   `check_admin_referer()` — real CSRF protection existed at runtime, in the SAME function, one
   line before the flagged code. PHPCS still flagged every call site as `NonceVerification.Missing`
   because the sniff only recognizes literal, direct, unqualified calls to
   `wp_verify_nonce()`/`check_admin_referer()`/`check_ajax_referer()` — a call to *any* wrapper
   around those functions, however thin, is invisible to it. This is a distinct trap from claim 1
   (which is about a call graph spanning two functions): here the indirection is a single hop
   inside the same function, and the sniff still can't see through it. The fix is the same shape
   as claim 1's redundant-check fix: inline the direct call (`check_admin_referer($nonce) ||
   !current_user_can(...)`) at each site, remove the now-unnecessary wrapper if nothing else uses
   it, and add regression tests for any call site that had none before (inlining can expose real
   test gaps — see Implications below).

## Key Concepts

- **Per-function sniff scope**: PHPCS sniffs (including WordPress-Extra's `NonceVerification`)
  only see the AST of the function/method currently being walked. A `wp_verify_nonce()` call in
  method A does not suppress a warning in method B, even if A always calls B after verifying.
- **The redundant-check fix**: for a private helper only reachable post-verification, add the
  *same* nonce check (same field name, same action string) at the top of the helper too. This is
  functionally a no-op at runtime (the check can never fail, since the caller already died on
  invalid nonce) but silences the sniff and adds real defense-in-depth if the helper is ever
  called from a new code path later.
- **The dead-code trap**: if the flagged method's registering `add_action()`/`add_filter()` call
  is commented out (grep for the method name — if its only non-definition reference is inside a
  comment, it's unreachable), do not paste in a nonce check. Verify with a repo-wide grep first,
  then delete the method. Adding a nonce check to dead code doesn't fix anything and leaves the
  false impression the flow is still live.

## Architecture / Mechanism

The verification loop that actually matches what Plugin Check runs, without needing WordPress.org's
own tool:

```
cd "%TEMP%/phpcs-check"
php vendor/bin/phpcs --standard=WordPress-Extra --sniffs="WordPress.Security.NonceVerification" \
  --report=full <file1> <file2> ...
```

This is a pre-existing global Composer project on this machine (composer.json/vendor already
installed with `wp-coding-standards/wpcs`, `phpcsstandards/phpcsextra`, etc.) — the exact toolchain
a sibling PR (#650) already used and documented as "the same engine Plugin Check runs under the
hood". Don't reinstall PHPCS per-task; this location is shared and reusable across all
seo-god WordPress-plugin Plugin Check tickets.

Restricting `--sniffs` to just the one rule ID avoids drowning in this plugin's large pre-existing
baseline of unrelated style debt (tabs-vs-spaces, Yoda conditions, output escaping elsewhere) —
running the full `WordPress-Extra` ruleset on any file in this plugin returns hundreds of
pre-existing violations that have nothing to do with the task at hand.

## Implications for Jengo

- On any future `wordpress-plugin/seo-god` Plugin Check ticket: run the scoped PHPCS sniff first
  to get *live* line numbers before touching code — the task description's numbers are a starting
  hint, not ground truth.
- Before writing a nonce check into a flagged location, check two things: (a) is this function
  itself a public entry point, or a private helper only called from an already-verified caller?
  (b) is the calling hook registration for this method actually active, or commented out? Route to
  "add redundant check" vs. "delete dead code" accordingly — don't default to pasting the task's
  boilerplate template everywhere.
- A `$_GET`-based handler flagged by `.Recommended` is often not a form submission at all (e.g. an
  external SaaS-initiated redirect callback) — a WP nonce can't exist in that context by design.
  Check what actually calls the handler before assuming the generic `$_POST['nonce']` template
  applies.

## Connections to Existing Knowledge

- Complements the general "task line numbers can be stale" pattern already seen across many
  ClickUp tasks in this codebase (unrelated PRs landing between report-generation and pickup).
- Same repo, same task series as `869efjug6`/`869efjugb`/`869efjugf`/`869efjugh`/`869efjugn`/
  `869efjugx`/`869efjuh5`/`869efjuh7` — all Plugin Check hygiene tickets on seo-god's WordPress
  plugin. Future sessions picking up the rest of that series should read this doc first.

## Actionable Takeaways

- Reuse `%TEMP%/phpcs-check` for any
  WordPress-plugin PHPCS/Plugin-Check verification task on this machine — don't re-provision.
- Grep for a flagged method's name repo-wide before fixing it; a commented-out `add_action()` is
  the tell that the real fix is deletion, not a nonce check.
