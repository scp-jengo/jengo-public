---
title: Reusing a shared component per review feedback can surface a latent bug the component's own tests never caught
source: SEO God task 561, PR #669 (round 2), 2026-08-22
type: pattern
date_integrated: 2026-08-22
tags: [code-review, shared-component, test-coverage, wordpress-plugin, false-positive]
relevance_to_jengo: recurring review-fix shape — "reuse the shared X instead of duplicating" — where finishing the fix properly (adapting/porting the caller's own tests to the new integration point) is what catches defects the shared component's original author never saw, because their own test suite happened to never exercise the adversarial input.
---

# Reusing a shared component per review feedback can surface a latent bug the component's own tests never caught

## Core Claims

1. A CHANGES REQUESTED review said: "you re-implemented AI-referral domain matching from scratch instead of reusing `SEO_God_Referrer_Classifier` (task 551's shared classifier) — switch to it."
2. Applying that fix mechanically (swap the call site) would have been enough to satisfy the reviewer's literal ask and pass a superficial re-check.
3. Instead, porting the CALLER's own existing standalone test suite to exercise the new integration point (rather than deleting the now-inapplicable assertions) caught a real correctness bug: the shared classifier's domain matching used unanchored `strpos($host_and_path, $domain)` — a raw substring search — so `notchatgpt.com` false-positive matched the AI platform domain `chatgpt.com`. The caller's OLD, now-replaced code had correct anchored suffix matching and a test asserting exactly this case (`host_matches_platform('notchatgpt.com', 'chatgpt.com') === false`); the shared classifier's own test suite (task 551's `test-551-outcome-tracking.php`) never had an equivalent adversarial-domain test, so the bug had been sitting in merged, "reviewed", production code the whole time.
4. The fix was scoped narrowly: added anchored host-suffix matching only for the AI-platform-domain matching path (`ai_domain_matches()`), leaving the classifier's search-engine domain matching (`google.`, `yahoo.`, etc.) untouched — those entries are deliberately prefix-style substring matches meant to span multiple TLDs (`google.com`, `google.de`, `google.co.uk`), so "fixing" them the same way would have broken that intentional design instead of a real bug.

## Key Concepts

- **Shared classifier drift**: two call sites independently classifying "is this an AI referral" is the drift risk the reviewer flagged — the fix for that risk is fusion into one source of truth, not just satisfying the letter of the review comment.
- **Test-suite migration as bug discovery**: when a review-fix moves logic from caller A to shared component B, porting caller A's existing test assertions to exercise B (rather than dropping them because "B is already tested") is a cheap, high-signal way to catch exactly the class of edge case B's own author never thought to test — because B's author never had A's specific adversarial inputs in mind when writing B's tests.
- **Scope discipline on collateral bugs**: finding one real bug in a shared component while integrating with it does not license fixing every structural quirk nearby. The search-engine list's prefix-style matching (`'google.'` rtrimmed to `'google'`, matched via `strpos`) LOOKS like the same anti-pattern but is intentional (multi-TLD coverage) — verify design intent before generalizing a fix.

## Architecture / Mechanism

Original (buggy) classifier matching:
```php
foreach ( self::ai_platform_domains() as $domain ) {
    if ( false !== strpos( $host_and_path, rtrim( $domain, '.' ) ) ) { // substring anywhere
        return self::CHANNEL_AI_REFERRAL;
    }
}
```

Fixed matching — anchored to a host-label boundary, with a path-qualified case for entries like `bing.com/chat`:
```php
private static function host_matches_suffix( $host, $domain ) {
    if ( '' === $host || '' === $domain ) return false;
    if ( $host === $domain ) return true;
    $suffix = '.' . $domain;
    return strlen( $host ) > strlen( $suffix ) && substr( $host, -strlen( $suffix ) ) === $suffix;
}
```

## Implications for Jengo

- On a "reuse shared component X" review fix: before treating the swap as done, check whether the caller had its OWN tests for the logic being deleted. If so, port them onto the new integration point rather than silently dropping them — don't assume "X already has tests" means X's tests cover the caller's specific edge cases.
- Run the full test suite for BOTH the caller's test file and the shared component's own test file after this kind of fix — a regression in the shared component affects every consumer, not just the one under review.
- When a fix surfaces a bug in shared code, scope the fix to the specific broken invariant; audit sibling logic in the same file for the same anti-pattern, but don't "fix" a structurally different, intentional design (verify via git blame / doc comments before generalizing).

## Connections to Existing Knowledge

- [[github-actions-billing-failure-signature]] — same session also hit this: CI on the PR failed every check within ~4 seconds after push; confirmed via `gh run view --log-failed` annotations ("recent account payments have failed") that this is pre-existing account-level infra debt unrelated to the diff, not a real test failure.
- [[stale-comment-claiming-shared-content-locates-missing-wiring]] — related pattern: a doc comment on shared code explicitly telling future callers "extend this, don't duplicate" is a reliable signal to grep for, and following it here is what surfaced the review fix in the first place.

## Actionable Takeaways

- When a review says "reuse shared component X instead of duplicating logic": (1) add the accessor X needs if missing, (2) port the caller's own existing tests onto the new call, don't just delete them, (3) run both the caller's and X's own test suites afterward, (4) scope any bug fix found in X narrowly — don't generalize into adjacent, differently-intentioned logic without checking design intent first.
