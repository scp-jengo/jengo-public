---
title: A "remember me"/extended-lifetime flag set at login can silently not survive the first token rotation
source: JengoWork task 1743 (iam-system, PR #100), review session, 2026-09-07
type: pattern
date_integrated: 2026-09-07
tags: [code-review, auth, cookies, session-lifetime, iam-system, deferral-target-check]
relevance_to_jengo: reusable review check for any "remember me"/extended-session feature backed by a rotating refresh token, distinct from but adjacent to the existing PARALLEL-LOGIN-CONTROLLER-DUPLICATES-COOKIE-LITERAL check
---

# Extended-lifetime flag lost on token rotation

## Core Claim

When a login feature adds an extended-lifetime flag (remember-me, "stay signed in") that
sets a longer expiry on TWO independent session mechanisms — a framework-managed cookie
(e.g. ASP.NET Core's cookie auth, `SignInAsync` with `AuthenticationProperties`) and an
app-managed rotating token (a refresh-token cookie reissued by a dedicated `/auth/refresh`
endpoint on every access-token expiry) — the two mechanisms do NOT durably honor the flag
the same way, even when both are set correctly at the moment of login.

## Key Concepts

- **Framework-managed cookie (durable):** ASP.NET Core's cookie authentication handler
  computes its own sliding-expiration renewal from the ORIGINAL ticket span
  (`expiresUtc - issuedUtc`), not from the global `ExpireTimeSpan` option, whenever
  `AuthenticationProperties.ExpiresUtc` was explicitly set at sign-in. So a persistent
  cookie signed in with `IsPersistent = true, ExpiresUtc = now + 30d` keeps renewing
  toward "now + 30 days" on every request past the halfway point, indefinitely, as long
  as the user stays active. The remember-me choice is baked into the ticket itself and
  survives every renewal automatically.
- **App-managed rotating token (fragile):** a refresh-token cookie reissued by a
  hand-written endpoint (`POST /auth/refresh`) on every 401-triggered access-token
  renewal has no equivalent built-in memory. If that endpoint's own code recomputes
  `Expires = now + orgConfiguredDefaultDays` on every rotation with no reference to
  whatever flag was true at the ORIGINAL login, the extended lifetime silently collapses
  to the ordinary default the moment the token is first rotated — which, for a short
  access-token lifetime (e.g. 15 minutes), can happen within minutes of a remember-me
  login during completely normal active use.

## Key Relations

- A login endpoint setting both cookies correctly at sign-in time proves the FEATURE
  works at login — it says nothing about whether it survives the app's own token
  rotation lifecycle, which is a structurally separate code path (a different endpoint,
  often not exercised by the login endpoint's own tests at all).
- This is a narrower, more specific instance of the DEFERRAL-TARGET CHECK reviewer
  pattern: a PR's own comment characterizing an issue as a "narrow edge case" deserving
  a separate follow-up task is a claim to verify by tracing the actual mechanism (here:
  what triggers the rotation, how often, and what happens to a user who is active for a
  bit and then walks away for longer than the rotated-down default but less than the
  promised extended lifetime), not to accept at face value.
- Distinct from the existing PARALLEL-LOGIN-CONTROLLER-DUPLICATES-COOKIE-LITERAL check
  (task45/PR#85 on the same repo): that pattern is about several SIBLING login
  controllers each hardcoding a stale literal instead of reading a shared resolved
  config value. This pattern is about a SINGLE rotation endpoint correctly reading the
  resolved config value, but having no way to know a per-session extended-lifetime
  choice was ever made, because that choice was never persisted anywhere the rotation
  logic can see it.

## Implications for Jengo

When reviewing (or implementing) a remember-me/extended-session feature backed by a
rotating refresh token, always trace the ROTATION endpoint, not just the login endpoint:
- Does the rotation logic have any way to know the original login's extended-lifetime
  choice (a column on the refresh-token row, a claim on the token itself)?
- If not, does a single rotation collapse the lifetime back to the ordinary default?
- If yes, is that acceptable given how the rotation is actually triggered (a fixed
  timer vs. on-demand 401-triggered, which for a short access-token lifetime fires
  during almost any real usage session)?
- The severity is usually narrower than "the whole feature is broken" — a rolling
  window on the shorter default, refreshed by any activity within that window, still
  delivers session continuity for continuously-active users. The real gap is the
  specific "active for a bit, then away for longer than the short default but less
  than the promised extended one" case. State this precisely rather than either
  over- or under-stating the severity.
- The correct fix (confirmed appropriately deferred here, since it needs an additive
  EF Core migration): persist the extended-lifetime choice on the refresh-token
  entity itself and carry it forward on every rotation
  (`Math.Max(orgConfiguredDays, extendedFloor)` recomputed at rotation time too, not
  just at login).

## Connections to Existing Knowledge

- `iam-system-session-length-869e-task45-pr85-opened.md` — the sibling
  hardcoded-cookie-literal pattern on the same controller family in this repo.
- The reviewer prompt's own "DEFERRAL-TARGET CHECK" and "ORTHOGONAL-DEFERRED-DECISION"
  patterns — this is a worked example of correctly applying both: verifying the
  deferred follow-up's own severity claim by tracing the actual trigger mechanism,
  then approving because the deferral target (task 2977) genuinely and completely
  covers the gap with a concretely-scoped fix.

## Actionable Takeaways

- On any future iam-system session-length/remember-me task, check whether task 2977
  (RefreshToken needs its own `RememberMe`/`ExtendedLifetime` column, additive
  migration, carried forward through `RefreshTokenAsync`) has shipped before assuming
  the 30-day remember-me promise is fully durable.
- Generalize the check to any codebase with a similar split (a framework session
  cookie plus an app-level rotating refresh token) before approving a "stays signed
  in for N days" acceptance criterion — the rotation endpoint is the one place the
  promise is likely to leak, and it's easy to miss because the login endpoint's own
  tests (correctly) never call it.
