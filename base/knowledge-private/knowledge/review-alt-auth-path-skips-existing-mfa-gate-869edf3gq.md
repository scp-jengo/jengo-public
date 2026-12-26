---
title: New SSO/alt-auth login path silently bypasses an existing MFA gate
source: code reviews of several alternate-login PRs (2026-08)
type: pattern
date_integrated: 2026-08-04
tags: [security, authentication, code-review, sso, oauth, mfa, 2fa]
---

# New SSO/alt-auth login path silently bypasses an existing MFA gate

## Core Claims

1. When a codebase adds a second way to authenticate into an EXISTING user account (OAuth/OIDC SSO callback, magic-link, OTP login, API-key exchange) alongside a PRIMARY password-login path that already enforces a second factor, the new path's author reliably re-implements identity resolution (find-or-create-by-email, `IsActive` check) but not the second-factor gate, because the PR's own stated purpose is the new plumbing, and token issuance reads as the trivial last step, not a place a separate security control lives.
2. This is invisible to a description-only or test-count-only review: the PR can build clean, pass every new test it wrote, and still leave the exact account it names as the target (an admin/owner account) reachable with no second factor.
3. Detection is cheap and mechanical: grep the new path's token-issuance call site for the same boolean/flag the primary login path checks before calling the same token-issuing method.

## Key Concepts

- **Primary auth path**: the pre-existing, already-hardened login flow, gated on the user's "two-factor enabled" flag before a token is issued; the code must be verified through a separate verify step first.
- **Alt auth path**: the new SSO/OAuth callback, magic link or OTP verification, which resolves the same user row (by email match) and issues a token immediately, with no two-factor check anywhere in the method.
- **Identity-resolution vs. security-gate split**: these are two logically separate concerns bolted onto the same primary-path function. A new path that only copies identity resolution silently drops the security gate half.

## Key Relations

- A new auth path built by "reuse the existing find-or-create-by-email + IsActive check, then issue a token" is a claim that it reaches parity with the primary path. That claim must be verified against EVERY check the primary path performs before token issuance, not just the ones that came along for free.
- The bug is invisible in the diff's own new files; it only becomes visible by cross-referencing the UNCHANGED primary-path file the PR never touches.

## Architecture / Mechanism

```
Password login:  verify password
                 -> if (user.TwoFactorEnabled) { send code, return pending, token withheld }
                 -> verify-2fa step validates code -> THEN issue token

Alt login:       resolve/create user by email
                 -> if (!user.IsActive) reject
                 -> issue token   <- no TwoFactorEnabled check at all
```

Both paths converge on the same token-issuing call, but only one of the two call sites is gated.

## Implications for Jengo

- Every future SSO / passwordless integration task Jengo implements or reviews for an app that has its OWN MFA/2FA must explicitly re-derive parity against the primary login path's full pre-token-issuance checklist, not just `IsActive`.
- Added as a numbered check ("ALT-AUTH-PATH-SKIPS-EXISTING-MFA-GATE") in the review prompt, in the same style as the existing checks.

## Lessons from repeated occurrences

1. **Remediation options must be verified as reachable.** Of two remediation options a review offered ("block SSO for 2FA accounts" vs "route through the existing verify-2fa step"), only one was available in one codebase: the 2FA feature was backend-complete but frontend-absent, so routing through it would have meant building a whole UI. Before assuming the more graceful option is the safer default, verify it is actually reachable (frontend route exists, the API response shape is already consumed somewhere).
2. **Pre-existing is not the same as new-in-the-PR.** When the same bypass is found in code the PR under review did not touch, it is not a blocking finding on that PR; file it as its own follow-up task (proportionality precedent).
3. **Backend endpoint reuse is not frontend page reuse.** A shared backend verify endpoint was reusable, but the existing 2FA page was built for the emailed-link click-through (it reads the code from the URL), so a different alternate-auth landing page needed its own manual code-entry form.
4. **Architectural cause.** After the same defect shape turned up in several sibling controllers (magic link, email OTP, SMS OTP), the underlying cause was clear: a low-level "log in without password" primitive was public, ungated and invitingly named. The fix introduced a single 2FA-aware entry point that all passwordless flows use, returning the same "requires two-factor" response shape as the password path. The highest-leverage structural fix is making the ungated primitive non-public so a new accidental caller becomes a compile error.
5. **Exempted call sites are claims too.** When a PR declares one call site exempt ("a passkey login is a recognized standalone strong factor"), verify the premise: that holds only if the ceremony actually enforces user verification (configuration "required" rather than "preferred"). Record it as a named follow-up rather than accepting the exemption by reputation.

## Actionable Takeaways

- Whenever reviewing (or implementing) a new alternate login/session-issuance path: locate the primary path's full function, list every check between credential verification and token issuance, then confirm each one independently against the new path. Do not accept "resolves to the same User row" as proof of parity.
- Check every alternate entry point (SSO callback, magic link, OTP, API-key exchange, password-reset-then-auto-login) by default, not only when SSO is explicitly being added.
- Re-verify a fix independently before merging (read the shared gate directly, confirm response shapes match across all fixed paths, confirm via a full-tree grep which UI paths actually call the endpoint).
