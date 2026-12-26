---
title: CSP + per-request nonce hardening recipe for a hand-rolled Node http.createServer app
source: JengoWork task 1481 (Hardening: security-review router en portal), jengo-cloud-workspace, 2026-09-05
type: pattern
date_integrated: 2026-09-05
tags: [security-hardening, csp, nonce, node, http-headers, rate-limiting, audit-task]
relevance_to_jengo: several Jengo-adjacent apps are small hand-rolled Node `http.createServer`
  servers (no Express/Helmet) — this is the concrete, tested recipe to reach for instead of
  re-deriving CSP/header hardening from scratch each time.
---

# CSP + nonce hardening for a plain Node http server (no framework)

## Core pattern

For an app with no Express/Helmet (raw `http.createServer`, hand-rolled routing — e.g.
`jengo-cloud-workspace/portal/{server,router}.js`), header hardening is a small, self-contained
addition:

1. A `securityHeaders()` helper returning a fixed object (`X-Content-Type-Options: nosniff`,
   `X-Frame-Options: DENY`, `Referrer-Policy: no-referrer`, `Permissions-Policy: ...`,
   `Strict-Transport-Security: ...` when the app is always behind an HTTPS reverse proxy) —
   spread (`...securityHeaders()`) into every `res.writeHead(...)` call across the file. Cheap,
   mechanical, high-value; duplicate the helper per-process file if the codebase already
   duplicates other small helpers between files (matching existing convention beats introducing
   a new shared-module layer for a hardening pass).
2. **JSON/API responses**: `Content-Security-Policy: default-src 'none'` (JSON never loads
   resources — this is the tightest possible policy, zero risk of breaking anything) +
   `Cache-Control: no-store` on anything session-sensitive.
3. **HTML responses with an inline `<script>` block** (the common case for a small hand-rolled
   app that ships its JS inline rather than as a separate bundled file): generate a fresh
   `crypto.randomBytes(16).toString("base64")` nonce **per response**, inject it into the page
   via a `{{NONCE}}` placeholder replace (same mechanism as an existing `{{USER}}` placeholder,
   if the app already does one), add `nonce="{{NONCE}}"` to that one `<script>` tag, and set
   `script-src 'self' <any external CDN host the page loads> 'nonce-<value>'` in the header.
   **Do not add a nonce attribute to `<script src=...>` (external) tags** — those are already
   authorized via the host in `script-src`; nonce is only needed on the inline block. Do not add
   `'unsafe-inline'` alongside a nonce — spec-compliant browsers ignore `'unsafe-inline'` whenever
   a nonce-source is present anyway, so leaving it out costs nothing and keeps the policy strict
   for any browser that doesn't (an injected payload without the correct nonce simply does not
   execute).
4. **Inline `<style>` blocks / inline `style="..."` attributes**: nonces don't work for these the
   same way — attribute-level `style="..."` specifically requires `'unsafe-inline'` in
   `style-src` regardless of nonce placement. Pragmatic choice: allow `'unsafe-inline'` for
   `style-src` only (CSS injection is a much lower-severity primitive than script injection) while
   keeping `script-src` strict.
5. **Verification that actually proves the nonce is wired correctly** (a curl-only check is not
   enough — CSP is enforced by the browser, not the server): fetch the page twice, confirm the
   nonce value in the `Content-Security-Policy` response header exactly matches the nonce value
   embedded in the served HTML body (a copy-paste bug here silently breaks the page for every
   real browser while a plain `curl -D -` header dump looks perfectly fine). Then run a real
   headless-browser pass (Python `playwright`, works even with no Claude-Code browser/MCP tool
   configured — see
   [[headless-orchestration-no-browser-mcp-transient-playwright-install]]) and assert zero CSP
   violation console messages (`"Refused to..."` / `"Content Security Policy"` substrings) and
   zero `pageerror` events, not just a 200 status code.

## x-forwarded-for trust reasoning (rate-limiting a proxied-only app)

When the app's own `BIND` is `<ip-address>` and the only realistic ingress is a same-host reverse
proxy (IIS/nginx) — i.e. the process is architecturally unreachable from anywhere except that
proxy — trusting the first `x-forwarded-for` entry for per-client rate-limiting is safe and,
critically, *necessary*: `req.socket.remoteAddress` is always the proxy's own loopback address,
so keying a rate-limiter off the raw socket address would silently lump every real client
together into one bucket (a functional bug, not just a missed hardening opportunity). Confirm the
proxy actually is the sole ingress (bind address + no public listener anywhere else) before
relying on this — if that assumption doesn't hold, XFF becomes spoofable and this shortcut is
wrong.

## Worked example: severity triage under an audit-style task's own flexibility clause

Task 1481's own description said "Bevindingen fixen of als taken terugleggen" (fix findings, or
put them back as tasks) — this is the same latitude the orchestration prompt's own "EXCEPTION —
audit-style tasks" rule describes, but stated by the task itself. Applied concretely:
- Fixed directly (high severity, in-scope-branch code): missing rate-limiting + a missing
  per-user concurrent-session cap (session creation spawns a real OS process, unbounded); missing
  security headers entirely.
- Filed as follow-up tasks instead of forced into the same PR, each for a *specific, stated*
  reason rather than "too much work": a medium-severity item whose code lives only on a sibling
  *unmerged* branch (touching that branch directly would risk colliding with its reviewer), a
  live firewall change on the host the agent itself runs on (squarely the PRE-IMPLEMENTATION
  HUMAN GO-AHEAD GATE case, filed at `needs input` rather than `todo`), and a low-severity
  secrets-storage improvement (not urgent).
- Cookie flags/TTL were reviewed and found *already* compliant (`HttpOnly`/`Secure`/
  `SameSite=Lax`/scoped `Path`) — including a specific negative finding worth writing down: the
  `__Host-` cookie prefix is *not* applicable here despite looking like an obvious hardening win,
  because it requires `Path=/`, and this app deliberately scopes its cookie to `Path=/workspace`
  to keep it away from sibling apps sharing the same domain. Applying `__Host-` would have been a
  regression, not an improvement — worth checking spec preconditions before applying a "hardening
  checklist" item mechanically.

## Connections to Existing Knowledge

- [[jengo-cloud-workspace-foundation-pr-and-manual-deploy-1157]] — same repo; this task's PR #6
  is another example of the established stack-on-`feature/foundation` convention.
- [[headless-orchestration-no-browser-mcp-transient-playwright-install]] — same "Python
  playwright is usually already available even with no browser MCP tool" fact, used here to
  verify CSP wiring rather than a UI change.
