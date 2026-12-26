---
title: Verifying a JWT 401-refresh-retry interceptor needs a crafted expired token, not a corrupted one
source: task 810, SEO God, 2026-08-27
type: discovery
date_integrated: 2026-08-27
tags: [jwt, testing, playwright, refresh-token, clock-skew, seo-god]
relevance_to_jengo: recurring pattern for any auth-session task across .NET/JWT-backed frontends (SEO God, a client Insights, Hazina-based apps)
---

# Verifying a JWT 401-refresh-retry interceptor needs a crafted expired token, not a corrupted one

## Core Claims
1. A "corrupt the access token" test technique (setting `localStorage.accessToken` to a
   garbage string) does not exercise the same code path as a real expired token — it fails
   JWT *signature* validation, not *lifetime* validation, and can trigger a different backend
   error (`Invalid access token` from `GetPrincipalFromExpiredToken` returning null) than the
   one a real 60-minutes-later expiry produces.
2. ASP.NET Core's default `TokenValidationParameters.ClockSkew` is 5 minutes. Setting
   `AccessTokenExpirationMinutes` to `0` (or even a few minutes negative) is *not* enough to
   force a real 401 on a freshly issued token — it still validates as "not yet expired" within
   the skew window.
3. Globally lowering `AccessTokenExpirationMinutes` via an env var (`JWT__AccessTokenExpirationMinutes=-10`)
   to force expiry affects *every* token issuance for that server process, including the fresh
   token returned by the refresh-token endpoint itself — so a refresh-and-retry test built this
   way will see the retried request 401 again too, which looks like a broken interceptor but is
   actually just the test's own token perpetually expiring at issuance.
4. The correct technique: decode the real (valid) token's claims client-side with the same
   library used to sign it (e.g. Python's `pyjwt`, same `HS256` secret the backend is
   configured with in the dev environment), rewrite `exp`/`iat` to be safely in the past
   (well beyond the 5-minute skew, e.g. -600s), and re-sign. This produces a token that is
   validly signed (passes signature check) but genuinely expired (fails lifetime check) —
   the exact real-world shape of "access token aged past its lifetime mid-session."

## Key Concepts
- **Signature validation vs lifetime validation** are two independent checks in
  `TokenValidationParameters`; a garbage string fails the first, a stale-but-real JWT fails
  only the second. An interceptor meant to handle #2 needs a test that produces #2, not #1.
- **Clock skew** is validation leniency added to absorb clock drift between issuer and
  validator; it silently defeats "expire in N minutes" tests when N is small.

## Architecture / Mechanism
Backend: `Hazina.Auth.Identity.Services.JwtService` (shared package, used by SEO God and other
Hazina-based apps) reads `JWT:AccessTokenExpirationMinutes` from config once at construction
and applies it to every `GenerateAccessToken` call — register, login, AND refresh all go
through the same method, so there's no way to give only the *first* issued token a short
lifetime via config alone.

## Implications for Jengo
Any future task verifying a JWT refresh/expiry flow on a Hazina-based .NET app (SEO God,
others) should reach for the crafted-token technique directly rather than iterating through
env-var expiration hacks — it's faster and produces the one shape of "expired" that actually
matters for the code under test.

## Connections to Existing Knowledge
- Sibling to the broader "headless verification without a browser" pattern family in
  `jengo-system-private/CLAUDE.md` (multiple `headless-verify-*` entries) — this is the
  browser-*required* case (the fix is a client-side interceptor, so the browser is the thing
  under test), but the token-crafting sub-technique is reusable in non-browser JWT
  verification too.
- Related gotcha: when a secret is also copied into a boot-time safety guard (a constant used to refuse startup if production falls back to the dev default), rotating the config value without that constant silently disarms the safety net. Grep for the literal secret value repo-wide before considering a secret rotation complete, not just the config key.

## Actionable Takeaways
- When a task needs "simulate an expired JWT": craft a re-signed token with the same secret,
  don't corrupt the string and don't rely on a near-zero expiration config.
- When rotating any hardcoded secret, grep the whole repo (`grep -rn "<old-secret-value>"`) for
  a second copy before declaring the rotation complete — a value used for comparison/validation
  elsewhere (not just the config it's "supposed" to live in) is easy to miss.
