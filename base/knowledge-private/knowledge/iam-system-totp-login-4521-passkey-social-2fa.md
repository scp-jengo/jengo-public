---
title: A 2FA-at-login fix that covers the shared path still needs every sibling login path checked
source: JengoWork task 4521, PR review session 2026-09-30
type: pattern
date_integrated: 2026-09-30
tags: [iam-system, mfa-bypass, review, parallel-implementation, security]
relevance_to_jengo: any future MFA/2FA task on a multi-method identity provider must check every login path, not just the password/email-2FA ones.
---

# TOTP-at-login fix: real fix, but check the sibling login paths

## Core Claims
1. The PR's fix was correctly implemented: the shared login-completion methods now short-circuit into a TOTP challenge before issuing any token, mirroring the existing email-2FA branch. Verified by diffing both methods line by line against the pre-PR copy.
2. Every entry point that routes through the shared completion pair (magic link, email OTP, SMS OTP, the 2FA completion path) inherits the new gate for free. Confirmed by grepping each controller.
3. Login paths that issue tokens through their own code (a passkey path calling a lower-level login helper directly, and an OAuth/SSO service with its own token issuance) never consulted the second-factor setting. They were not broken by this PR and were not named in its Done-when, so the review flagged them as a separate follow-up instead of expanding scope.

## Implications for Jengo
- This extends the existing ALT-AUTH-PATH-SKIPS-EXISTING-MFA-GATE review check: the root cause can sit in the identity provider itself, not in the downstream consumer.
- A task touching MFA enforcement should enumerate ALL login entry points. A grep for every caller of token-issuance methods is the fast way to list them.

## Connections
- Siblings from the same bundled PR: `iam-system-delete-user-stateless-jwt-survives-plus-bundled-pr-missing-frontend-4479.md` and `iam-system-totp-lockout-4523-incomplete-reset-plus-parallel-endpoint.md`.
- Extends `knowledge/review-alt-auth-path-skips-existing-mfa-gate-869edf3gq.md`.

## Actionable Takeaways
- The PR went back to the author for the missing test coverage the task's "How to test" section describes.
- The sibling-path gaps were recorded as a separate follow-up recommendation.
