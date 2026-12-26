---
title: Playwright browser-verifying a Host-header-gated staging site (no DNS)
source: task 1407 (JengoWork board 35, ilsedelangerecords-wordpress, video-hero review)
type: tool
date_integrated: 2026-09-04
tags: [playwright, verification-gate, host-header, staging, no-pr-deploy]
relevance_to_jengo: extends an existing curl-only Host-header verification pattern to real
  browser/DOM checks, needed whenever the VERIFICATION GATE requires a live browser round trip
  against a site that isn't DNS-live
---

# Playwright browser-verifying a Host-header-gated staging site (no DNS)

## Core Claims

1. `ilsedelangerecords-wordpress` (and any project using the same DNS-independent deploy
   pattern documented in `ilsedelangerecords-no-pr-ftp-deploy-git-drift-1336.md`) is only
   reachable by hitting the server's raw IP with a specific `Host:` header — the public
   domain resolves to an unrelated legacy site.
2. That existing knowledge doc only covers `curl -H "Host: ..."` verification. A real
   browser/DOM check (required by the VERIFICATION GATE for UI work) needs a different
   technique, because Chromium/Playwright's `extra_http_headers={"Host": "..."}` fails
   outright.
3. `page.goto("http://<ip>/", extra_http_headers={"Host": "..."})` throws
   `net::ERR_INVALID_ARGUMENT` — Chromium treats `Host` as a forbidden/unsettable header via
   this API, unlike ordinary headers.
4. The fix: launch Chromium with `--host-resolver-rules="MAP <hostname> <ip>"` and then
   `page.goto("http://<hostname>/")` normally (real hostname in the URL, no header hacking).
   Chromium's built-in host-resolver override applies to the WHOLE browser instance, so every
   navigation and every sub-resource (iframes, XHR, images) on the page also resolves
   correctly with no further wiring — this matters for a page like this task's video-hero,
   where the YouTube iframe embed's `origin` param and any same-page fetches need to keep
   working too.

## Key Concepts

- **Host-header staging pattern**: a site not yet DNS-live is verified against the real
  server IP with an explicit `Host` header matching what production DNS will eventually
  point there — same technique `deploy.py` itself uses to push files.
- **`--host-resolver-rules`**: a Chromium launch flag (`chromium.launch(args=[...])` in
  Playwright) that remaps a hostname to an IP at the browser's own DNS-resolution layer,
  before any request is made — distinct from and more complete than per-request header
  injection.

## Architecture / Mechanism

Chromium's network stack forbids scripts/automation from directly setting a small set of
"forbidden" headers (`Host`, `Origin`, `Referer`, several others) via the ordinary
extra-headers API, for the same reason browsers forbid it in `fetch()`/`XMLHttpRequest` —
these headers carry security-relevant meaning the browser itself must control. Playwright's
`extra_http_headers` context/page option is a thin wrapper over that same API, so it inherits
the restriction and throws rather than silently stripping the header. `--host-resolver-rules`
sidesteps this entirely by working at DNS resolution instead of the HTTP layer: the browser
is told "when anything asks to resolve `ilse.example.com`, answer with
`<origin-ip>`" — the resulting request then has a completely normal, browser-generated
`Host` header (matching the URL you navigated to) that needed no manual override at all.

## Implications for Jengo

- Any no-PR / FTP-deploy / not-yet-DNS-live project verified via the Host-header curl
  technique can now ALSO get a full live-browser VERIFICATION GATE pass (click interactions,
  DOM state assertions, JS-driven UI like the iframe-API sound toggle here) — not just a
  static HTML grep.
- This generalizes beyond this one project to any staging environment reached by
  IP+Host-header instead of real DNS (a recurring shape across at least 2 projects so far;
  check for it whenever a task names a domain that resolves to something unrelated).

## Connections to Existing Knowledge

- Extends `ilsedelangerecords-no-pr-ftp-deploy-git-drift-1336.md` (the curl-only version of
  this same verification problem).
- Same family as the `headless-*` browser-verification patterns catalogued in
  `jengo-system-private/CLAUDE.md`'s tool list (transient Playwright install, dev-proxy to
  live remote, `page.route()` bundle swap, etc.) — this is the "Host-header-only staging"
  variant of that same toolbox.

## Actionable Takeaways

- When `extra_http_headers` with a `Host` key throws `net::ERR_INVALID_ARGUMENT`, don't fall
  back to code-only verification — use
  `p.chromium.launch(args=[f"--host-resolver-rules=MAP {hostname} {ip}"])` then
  `page.goto(f"http://{hostname}/...")` instead.
- Confirmed working end-to-end 2026-09-04: verified a YouTube iframe-API sound-toggle button
  (initial "GELUID AAN"/muted state, click → "GELUID UIT"/`aria-pressed=true`, matching
  `unMute`+`setVolume` calls) live against `ilse.example.com` via IP with zero DNS record
  and zero local hosts-file edit.
