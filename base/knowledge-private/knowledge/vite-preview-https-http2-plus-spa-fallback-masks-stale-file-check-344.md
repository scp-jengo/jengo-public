---
title: vite preview binds HTTPS/HTTP2 silently + its SPA fallback masks a "is this stale file still served" check
source: task 344 (SEO God, PR #791, favicon branding review)
type: discovery
date_integrated: 2026-08-31
tags: [vite, playwright, headless-verification, review-protocol, false-positive]
relevance_to_jengo: two compounding gotchas hit back-to-back while doing a real local
  browser verification of a merged PR — both are silent (no error pointing at the real
  cause) and both would have produced a wrong conclusion if not caught.
---

# vite preview HTTPS/HTTP2 default + SPA-fallback false-positive on a removed-file check

## Core Claims

1. `vite preview` can bind an HTTPS (HTTP/2) listener with no visible config flag telling
   you so — a plain `curl http://localhost:<port>/` against it fails with "response ended
   prematurely" (curl) / "The response ended prematurely" (PowerShell
   `Invoke-WebRequest`), which reads like a dead server, not a protocol mismatch.
2. `vite preview`'s SPA catch-all serves `index.html` (200, `Content-Type: text/html`) for
   ANY path that isn't a real file in `dist/` — including a path that used to be a real
   file and was deliberately removed. A naive `curl .../vite.svg` returning `200` after a
   PR claims "vite.svg is removed" looks like the removal failed; it didn't — the local
   preview server has no way to know or care that a file was removed, it just falls
   through to the SPA shell for anything unmatched.

## Key Concepts

- **Silent protocol mismatch**: the project's own `vite.config.ts` had an HTTPS dev/preview
  setup (matching the task's own testing steps: `https://localhost:5198`), so `vite
  preview` defaulted to `Http2SecureServer` with zero extra flag on the command line I ran.
  The error surfaces on the CLIENT side (curl/PowerShell), not the server, and neither
  error message names "HTTPS" or "TLS" — you have to already suspect it and retry with
  `curl -sk https://...`.
- **SPA-fallback false positive**: this is the mirror image of the well-known "a 200 from
  an SPA dev server doesn't prove a real route exists" trap, applied to *removal*
  verification instead of *existence* verification. A `200 text/html` response for a
  removed asset path proves nothing about whether the file is gone — check
  `Content-Type` (a real static asset serves its own mime type; the fallback always serves
  `text/html`) or just `ls dist/` directly instead of trusting the HTTP status code alone.

## Implications for Jengo

- When verifying a PR's "stale file removed / 404s now" claim via a **local** `vite
  preview`/`vite dev`/similar SPA-fallback dev server: a 200 for the removed path is not
  evidence either way — check the response's `Content-Type` (fallback = `text/html`,
  real static file = its own real mime type) or just list the actual `dist/` directory.
  This class of bug (a stale file surviving on a REMOTE production server after local repo
  removal) is fundamentally not verifiable via a local dev/preview server anyway — it
  needs either a live prod check or, as in this PR's case, an explicit deploy-script fix
  whose logic can be read/compiled but not live-tested pre-deploy.
- When a `curl http://localhost:<port>/...` against a Vite (or any framework) preview/dev
  server returns a client-side connection error ("response ended prematurely" / "Could not
  connect" without a clean refused/timeout), check the project's own `vite.config.ts` /
  dev-server config for an HTTPS setup before concluding the server didn't start — retry
  with `curl -sk https://localhost:<port>/...` first, it's a one-line change and much
  cheaper than re-diagnosing a "dead" server that's actually alive and rejecting plaintext.

## Connections to Existing Knowledge

- Sibling entry to the long list of local-verification patterns already logged in
  `jengo-system-private/CLAUDE.md` under "Browser MCP / Playwright" (the "headless
  orchestration, no browser MCP" pattern family) — same host, same recurring need to prove
  a UI change works without a live deployed target.
- Distinct from (but same failure shape as) the general SPA-fallback "200 doesn't prove a
  real route" trap already documented for `curl`-only route verification — this is the
  same trap applied specifically to a *removal* claim rather than an *addition* claim.

## Actionable Takeaways

- Add `-Content-Type check` as a standard step whenever verifying "is file X still served"
  against any SPA-fallback-style local dev server, not just a raw status-code check.
- Default to `-k https://` (or check `vite.config.ts` first) when a Vite preview/dev server
  appears unreachable over plain HTTP on this host, before assuming the process died.
