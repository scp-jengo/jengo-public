---
title: OAuth login returnUrl open redirect + ASP.NET Core Identity confirmation tokens are replayable by default
source: task 967 (JengoWork review of a card-game project's account-system PR)
type: pattern
date_integrated: 2026-08-30
tags: [security-review, oauth, aspnet-core-identity, open-redirect, dotnet]
relevance_to_jengo: Jengo reviews auth/account systems across many repos. Two real, reusable findings surfaced on the FIRST full account-system
  PR in a new repo that no prior review-checklist entry covered.
---

# OAuth returnUrl open redirect + Identity confirmation-token replay

## Core Claims

1. A `Challenge()`/external-login-callback flow that threads a client-supplied `returnUrl` query
   parameter straight into a post-login `Redirect()` call is a classic open redirect — the
   frontend's own callers only ever send a same-origin value, but the HTTP endpoint itself has no
   validation, so a crafted direct login link with an external `returnUrl`
   redirects a real, successfully-authenticated user to an attacker-controlled page immediately
   after login. Impact is bounded (the session cookie is `HttpOnly`, so it never leaks to the
   redirect target) but it's a real phishing vector using the app's own legitimate login flow.
2. ASP.NET Core Identity's default `DataProtectorTokenProvider`-backed email-confirmation token
   (`GenerateEmailConfirmationTokenAsync` / `ConfirmEmailAsync`) is NOT single-use by construction.
   The token's validity is tied to the user's `SecurityStamp`, and `ConfirmEmailAsync` does not
   rotate that stamp — so the exact same token, if intercepted, can be replayed indefinitely until
   the framework's default 1-day `TokenLifespan` expires. Confirmed live by calling the confirmation endpoint twice with the identical token: it succeeds both times.
3. Neither finding is usually severe enough to block a merge on its own — #1 has no credential/
   token leak, #2 is idempotent (confirming twice has zero additional effect: no side effect
   beyond `EmailConfirmed = true`, which is already true after the first call). Both are worth
   naming as a follow-up in the review comment, not as a CHANGES REQUESTED blocker, when the rest
   of the account system is otherwise correctly scoped (server-side seat/session binding, hashed
   passwords, per-account data isolation).

## Key Concepts

- **Open redirect:** an endpoint that redirects to a URL taken from client input with no
  same-origin/allow-list check. Common on any "return to where I came from after login" flow.
- **DataProtectorTokenProvider:** ASP.NET Core Identity's default token provider for email
  confirmation, password reset, etc. — generates a protected payload embedding the user id,
  purpose, creation time, and the user's current `SecurityStamp`; validity requires all four to
  match, but nothing about it enforces single-use unless the calling code itself rotates the
  stamp or records used tokens.

## Architecture / Mechanism

`ConfirmEmailAsync(user, token)` only sets `EmailConfirmed = true` and saves the user — it never
calls `UpdateSecurityStampAsync`. Since the token's validity check only compares against the
current stamp (unchanged), the same token stays valid for every remaining minute of its
`TokenLifespan` (default `TimeSpan.FromDays(1)`), replayable at will.

The OAuth open redirect exists because `Url.Action(nameof(ExternalCallback), ...)` bakes
`returnUrl` into the challenge's own redirect URI unchanged, and the callback action reads it
straight back out of the query string with only a "is it non-empty" check — no origin comparison
against `Request.Host`/a configured frontend base URL.

## Implications for Jengo

When reviewing ANY new account/OAuth system (this applies to any ASP.NET Core account system), check for these two by
default, in addition to the review checklist's existing OAuth-state and password-hashing checks:

1. Grep every `Redirect(...)`/`Challenge(...)` call for a `returnUrl`/`redirectUri`/`next`-style
   parameter sourced from the request; verify it's validated against the app's own configured
   origin (or dropped/ignored) before being used as a redirect target.
2. For any email-confirmation / password-reset / magic-link token flow, check whether the
   confirming action rotates the security stamp (or otherwise invalidates the token) after
   success. If it doesn't (the ASP.NET Core Identity default), this is expected framework
   behavior, not a custom bug — note it as a minor finding rather than treating it as a sign the
   implementer got something wrong.

## Connections to Existing Knowledge

Sibling to the ALT-AUTH-PATH-SKIPS-EXISTING-MFA-GATE and CLIENT-CAPTURED-AUTH-PARAMETER-NEVER-
FORWARDED checks already in the review protocol (both are "read the actual auth code path, don't
trust the framework/task description's claim about what it enforces") — same family, different
concrete mechanism.

## Actionable Takeaways

- Live-test claims like "tokens expire and are single-use" with an actual replay call
  (`curl` the same confirm-email URL twice) rather than trusting the task description's own
  phrasing or a green build — this is cheap (one extra curl call) and caught a real, if low-
  severity, gap this session that a code-only read would have been easy to rationalize past
  ("the framework surely handles this").
- Not every finding needs to block a merge. Proportionality still applies to security findings:
  weigh actual exploitability (does it leak a credential/session, or just cause a UX oddity) before
  deciding CHANGES REQUESTED vs. approve-and-note-as-follow-up.
