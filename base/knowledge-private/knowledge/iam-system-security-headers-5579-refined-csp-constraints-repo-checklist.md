---
title: Security response headers for a single-page admin app - what a CSP has to allow, and why a ticked checklist is not evidence
source: JengoWork task 5579 (board 44), refinement session 2026-10-14
type: discovery
date_integrated: 2026-10-14
tags: [security-headers, csp, hsts, refinement, jengowork]
relevance_to_jengo: the next implementer of a CSP on a SPA served by its own API should not have to re-derive these constraints, and refinement of header findings on other repos can reuse the live-curl-first check.
---

# Security headers: CSP constraints found while refining

## Core claims
1. Check the live response headers with one `curl -I`, no browser. A missing-headers finding can be real at the reverse-proxy layer too, not only in the application code.
2. A security audit checklist in the repo that ticks CSP, frame-options, nosniff and referrer-policy is not evidence: grep the code and curl the live site.
3. When the SPA is served by the API itself (static files plus an index fallback), one middleware in the app covers the login, consent and admin pages.

## What a CSP must let through (derived from the admin UI source)
- Scripts: only the hashed bundle (no inline, no eval), so `script-src 'self'` is achievable. This is the part that actually blunts any HTML-injection sink in a preview component.
- Styles: tenant custom CSS injected as a `<style>` element and React `style` attributes make `style-src 'self' 'unsafe-inline'` unavoidable. Refuse url()/@import in tenant CSS on both server and client.
- Images: admin-entered http(s) logo/background URLs need `img-src 'self' data: https:`.
- Network: same-origin API and websocket hub, so `connect-src 'self'`; no external fonts, CDNs or third-party scripts.
- Do NOT add `form-action 'self'` (OIDC `form_post` responses) or a Permissions-Policy that restricts publickey-credentials (passkeys).
- If nothing frames the app, `frame-ancestors 'none'` is safe; a silent-renew flow that answers with a redirect to the client's own redirect URI should not break, but the spec asks for a real-client check anyway.

## Traps noted for the implementer
- Some API client modules default to a localhost base URL when the build variable is unset. `connect-src 'self'` would make that visible; confirm the production build sets the variable. Do not widen the CSP to hide it.
- HSTS is per HOST, and the host is shared with other apps: no includeSubDomains, no preload. Whether the app sees HTTPS depends on the proxy sending the forwarded-proto header (forwarded headers trust loopback only); verify after deploy.
- `no-referrer` is stricter than needed against cross-origin leaks of tokens in URLs but covers older browsers; the tokens-in-URL design itself is out of scope.

## Tooling note
A ~700 KB refinement skill file with very long lines defeats `Read`. Read it in windows of ~45 lines or grep the headings first.

## Outcome
Task moved backlog -> refined, value 8 / effort 3 / urgency 3 / risk 40 / intent_confidence 78, no open decision.
