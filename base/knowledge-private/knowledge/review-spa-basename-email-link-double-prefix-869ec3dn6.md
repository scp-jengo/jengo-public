---
title: Emailed deep-link path duplicates the SPA router's own basename prefix, masked by a non-representative test fixture
source: task 869ec3dn6, PR #82 (owner/iam-system, review round 1)
type: pattern
date_integrated: 2026-08-08
tags: [code-review, spa-routing, react-router, reverse-proxy, email-links, test-fixture-fidelity]
relevance_to_jengo: recurring code-review check — applies to any SPA hosted under a non-root basename that also emails deep links (magic links, 2FA callback links, password reset, invite accept)
---

# Emailed deep-link path duplicates the SPA router's own basename prefix

## Core Claims

1. When a React SPA is hosted under a non-root path via reverse proxy (IIS ARR, nginx
   `location /auth/`, etc.), the build tool's `base` config and `<Router basename="...">`
   must both carry that prefix — but any *backend* code that hand-builds a full URL for an
   email link is a **third, independent** place that same prefix has to be encoded correctly,
   with no compiler or router to enforce consistency between the three.
2. A configured `BaseUrl` setting that itself already includes the mount prefix
   (`https://host.tld/auth`) is a common, reasonable choice — but it means every hand-built
   `$"{baseUrl}/some-path"` string must NOT re-add that prefix, and it's easy for one call site
   to get this right and a sibling call site (added at a different time, by a different
   author) to get it wrong.
3. React Router's `basename` strip-and-match is silent on mismatch: a path that doesn't
   start with the configured basename simply matches no route and falls through to whatever
   catch-all exists (often `<Route path="*" element={<Navigate to="/dashboard" />} />`) —
   producing exactly the "bounces back to login/dashboard" symptom a bug report describes,
   with no error, no 404, no console warning.
4. A unit test asserting the built URL's *shape* (`Assert.Contains("/auth/magic-link?token=", url)`)
   passes even when the fixture's `BaseUrl` doesn't match production's actual value — because
   the assertion only checks for a substring, not full-path correctness against a specific,
   realistic `BaseUrl`. The bug is invisible to the test suite entirely.

## Key Concepts

- **SPA basename**: the path prefix `<Router basename="/auth">` (react-router) or `base: '/auth/'`
  (vite) strips from/prepends to every in-app route match and asset URL.
- **Reverse-proxy mount stripping**: IIS ARR / nginx forwarding `https://host/auth/*` to a
  backend that only ever sees `/*` internally (prefix stripped before the app sees the request).
  This is orthogonal to and independent of the SPA's own `basename` — the backend's own
  `BaseUrl` setting has to already reflect the PUBLIC (unstripped) URL shape for links it emails.
- **Twin-call-site drift**: two backend methods (`OtpService.SendLoginTwoFactorCodeAsync`,
  `MagicLinkService.SendMagicLinkAsync` in this case) each build a similar "public URL + route"
  string independently. One encodes the mount prefix correctly (`{baseUrl}/verify-2fa`, correct
  because `baseUrl` already ends in `/auth`); the other duplicates it
  (`{baseUrl}/auth/magic-link`, wrong — double `/auth/auth/`). Nothing forces these two string
  templates to agree with each other.

## Architecture / Mechanism

```
Deployed shape (this instance):
  IIS site -> proxies /auth/* to the IAM.API Kestrel app (ANCM strips /auth/ before Kestrel sees the request)
  vite.config.ts:        base: '/auth/'
  App.tsx:                <Router basename="/auth"> ... <Route path="/magic-link" .../> ... <Route path="*" element={<Navigate to="/dashboard"/>} />
  appsettings.Production.json  Email:BaseUrl = "https://host.example/auth"   (already includes the mount prefix)

  OtpService.cs:        $"{baseUrl}/verify-2fa?..."      => https://host/auth/verify-2fa      -- CORRECT (basename-strip leaves "/verify-2fa", matches route)
  MagicLinkService.cs:  $"{baseUrl}/auth/magic-link?..." => https://host/auth/auth/magic-link  -- WRONG (basename-strip leaves "/auth/magic-link", matches NO route, falls to "*" -> /dashboard -> unauthenticated -> /login)
```

The bug is invisible to:
- `dotnet build` / `dotnet test` (compiles fine, plain string concatenation)
- The PR's own new test (`MagicLinkServiceTests.cs`), which used a fixture
  `BaseUrl = "https://iam.example.com"` — no `/auth` suffix — so the assertion
  `Assert.Contains("/auth/magic-link?token=", url)` passes regardless of whether the real
  production `BaseUrl` already contains `/auth` or not.
- `npm run build` / `tsc` / the new frontend tests, since the frontend-side route
  (`/magic-link` under `basename="/auth"`) is correct in isolation — the mismatch only exists
  in the **backend's string template**, which the frontend test suite has no visibility into.
- A code-only diff review, since the offending line (`MagicLinkService.cs:78`) was **not
  touched by the PR at all** — it pre-dates the PR, and the PR's own stated root-cause
  ("no `/magic-link` route exists") was real and correctly fixed, just not the only thing
  standing between "click the email" and "land signed in."

Caught only by: reading the actual deployed `appsettings.Production.json` (`Email:BaseUrl`),
tracing what shape that config value has, and statically re-deriving what basename-stripped
pathname the browser would end up with — cross-checked live via `curl` against the real
deployed URL patterns for content-type/200 confirmation (a real click-through would need a
headless browser to catch the *client-side* routing failure specifically, since the server
happily 200s `index.html` for any path under `MapFallbackToFile`).

## Implications for Jengo

- Add this as a review check for any task touching an emailed deep-link (magic link, invite
  accept, password reset, 2FA callback, email verify) in an SPA-under-subpath deployment:
  whenever a diff or its surrounding file builds `$"{baseUrl}/{route}"`, find the SAME
  application's OTHER emailed-link builders (grep the service layer for other `{baseUrl}`
  concatenations) and confirm they all encode the mount prefix the SAME way — if one omits a
  prefix segment the other includes, at least one of them is wrong, and the deployed
  `BaseUrl` config value (not the dev-default) is what decides which one.
- When reviewing a new/changed test for a URL-building method, check whether the test's own
  `BaseUrl` fixture matches the shape of the REAL deployed config (with or without the mount
  prefix already baked in) — a fixture using a plain root URL when production's config
  includes a subpath (or vice versa) can make a broken production URL look correct in the
  test suite forever.
- This is a good candidate for a new numbered check in jengo-agi's `AgentCoordinator.cs`
  `BuildReviewTaskPrompt`, alongside the other ~27 "run BEFORE forming verdict" checks already
  accumulated there — same shape as the others (a specific, previously-missed bug class with a
  cheap, mechanical detection recipe).

## Connections to Existing Knowledge

- Distinct from, but same family as, the existing `ALT-AUTH-PATH-SKIPS-EXISTING-MFA-GATE` and
  `BACKEND-FLAG-UNCONSUMED-BY-FRONTEND` checks already in the review prompt: all three are
  "the diff's own stated fix is real, but a SIBLING mechanism the diff didn't touch silently
  defeats it in production." Where those two are about auth logic paths and unconsumed DTO
  fields, this one is specifically about URL/path-prefix string construction under a
  reverse-proxied SPA subpath deployment.
- Complements `knowledge/review-restricted-date-function-replacement-source-timezone-869efjugb.md`
  in spirit: both are "the code is syntactically fine and the tests are green, but a
  configuration/deployment-shape fact the code never checks against silently flips correctness."

## Actionable Takeaways

1. When reviewing any PR that adds/fixes an emailed link handler in an app deployed under a
   non-root SPA basename, always cross-check the LIVE deployed `BaseUrl`/equivalent config
   value against every `{baseUrl}/...` string-building call site in the codebase, not just the
   one the PR touched.
2. Treat a URL-shape unit test's fixture value as a claim to verify against the real deployed
   config, the same way a mocked DB or a fake API response would be — a fixture that
   contradicts production silently proves nothing.
3. `<Route path="*" element={<Navigate to="/dashboard"/>}>`-style catch-alls make broken deep
   links fail completely silently (200 response, no console error) — when verifying an emailed
   deep-link fix, don't stop at "the new route exists and its component is correct"; trace the
   exact string the backend emails and confirm it resolves to that route under the REAL
   deployed basename/proxy shape.
