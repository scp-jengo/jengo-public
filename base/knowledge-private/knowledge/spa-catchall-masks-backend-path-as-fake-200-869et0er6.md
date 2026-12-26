---
title: SPA catch-all route masks a wrong backend path as a false-positive HTTP 200
source: task 869et0er6 (a client Insights technical manual), 2026-08-31
type: discovery
date_integrated: 2026-08-31
tags: [playwright, screenshot-verification, spa, react-router, api-pathbase, a client-platform, headless-verification]
relevance_to_jengo: recurring trap when scripting Playwright screenshots or curl checks against any monorepo that serves a React SPA and an ASP.NET Core API from the same origin
---

# SPA catch-all route masks a wrong backend path as a false-positive HTTP 200

## Core Claims

1. `curl -o /dev/null -w "%{http_code}"` against `<internal-url>`
   and `.../agent/docs` both returned `200` — but both were actually the React SPA's `index.html`
   (React Router's `<Route path="*" element={<Navigate to="/" replace />} />` in `App.jsx`), not the
   real backend endpoints.
2. Root cause: `Program.cs` calls `app.UsePathBase("/api")`, so every backend controller route is
   mounted under `/api/...` regardless of the controller's own `[Route]` attribute. The frontend host
   serves the SPA for everything else via IIS static-file fallback. A bare `/swagger` or `/agent/docs`
   never reaches the backend at all — it 200s on the SPA shell, which itself then client-side-redirects
   to `/login` (invisible to a status-code-only check, and even to a naive Playwright screenshot taken
   before the redirect fires — the two screenshots were byte-identical at 552006 bytes to the sibling
   task's own login screenshot).
3. The fix was simply the `/api` prefix: `/api/swagger/index.html` and `/api/agent/docs` are the real
   endpoints and returned genuinely different, correct content (verified via `Content-Type` header:
   `text/html;charset=utf-8` streamed/chunked for real Swagger vs. a fixed-length static `text/html`
   for the SPA fallback — status code alone never disambiguates the two).

## Key Concepts

- **SPA catch-all fallback:** any React Router app with a `path="*" → redirect` (or similar) route will
  return HTTP 200 for literally any path under its origin, including typos, stale docs links, and wrong
  assumptions about API mounting. A 200 status code is not evidence a URL reached its intended handler.
- **`UsePathBase`:** ASP.NET Core middleware that prefixes every route without touching individual
  controller `[Route]` attributes — invisible unless you read `Program.cs`, and easy to forget when
  constructing URLs from a controller's route string alone.

## Key Relations

- Same-origin SPA + API hosting (common in monorepos like a client-platform, where IIS serves both from
  one domain) structurally creates this trap — it is not a client-platform-specific, it recurs anywhere
  a single-page app's router has a catch-all and the API is namespaced under a path prefix.
- This is a specific case of the more general "status-code-only checks are insufficient" pattern already
  documented elsewhere in this knowledge base for minified-bundle/API-discovery tasks — the fix here is
  the same family: check `Content-Type` / actual body shape, not just the status code.

## Architecture / Mechanism

`a client-platform/backend/frontend/src/App.jsx` — the SPA's router.
`a client-platform/backend/src/a client.Registry.API/Program.cs` — `UsePathBase("/api")` + Swagger/agent-docs
registration.

## Implications for Jengo

- Before scripting ANY Playwright screenshot capture or curl-based reachability check against a URL
  guessed from a controller's bare `[Route]`/endpoint name (e.g. `/swagger`, `/agent/docs`, `/health`)
  on a monorepo serving both a SPA and an API from one origin, grep `Program.cs` for `UsePathBase` first.
  If present, every backend URL needs that prefix.
- When a batch of screenshots in the same capture run come back suspiciously identical in file size,
  treat that as a strong signal of an SPA-fallback/redirect loop, not coincidence — verify by reading
  one of the images before trusting the whole batch.
- `curl -D -` (dump response headers) is cheap insurance before trusting any `-w "%{http_code}"`-only
  check on an unfamiliar host — `Content-Type: text/html` (fixed `Content-Length`) vs.
  `Content-Type: text/markdown`/chunked `text/html` was the actual tell here, available for free in the
  same request.

## Connections to Existing Knowledge

- `jengo-knowledge-private/knowledge/reverse-engineer-api-from-minified-bundle-no-source-869efqmgu.md` —
  same family: "content-type over status-code" as the general rule for telling a real route from an SPA
  200-fallback (that doc's own phrasing already names this rule; this doc is the first time it produced
  a concrete false-positive during actual screenshot capture, not just API discovery).
- `jengo-knowledge-private/knowledge/headless-orchestration-no-browser-mcp-transient-playwright-install.md` —
  the general "transient Playwright is usually available on this host" pattern this task relied on to
  capture the 11 real screenshots for the technical manual.

## Actionable Takeaways

- When writing a Playwright capture script for API-surface documentation on an ASP.NET Core + React
  monorepo, always check `Program.cs` for `UsePathBase` before guessing URLs.
- Add a one-line sanity check to any screenshot batch script: compare file sizes across screenshots that
  are supposed to show different content, and flag identical sizes for manual review before trusting the
  batch.

## Update 2026-08-31 (task 531, Password Manager) — same failure shape, root cause is a shipped code bug not a verification-script mistake

Same day, different repo, same "SPA fallback returns fake 200" symptom — but this time the mismatch
was IN THE MERGED BACKEND CODE, not in a URL guessed during ad-hoc verification. passwordmanager has
no `UsePathBase`; each controller hand-writes its own `api/` prefix. One controller
(`StandaloneCredentialsController`) shipped across two prior PRs (#21, #32) missing that prefix —
`[Route("credentials")]` instead of `[Route("api/credentials")]` — silently breaking every client call
(`.../api/credentials`) in production for months, with zero test coverage to catch it. Caught only by
a live curl round-trip during PR #52's review, fixed in the same PR. See
`jengo-knowledge-private/knowledge/controller-route-missing-api-prefix-masked-by-spa-fallback-531.md`
for the full writeup and the resulting new review-protocol check.
