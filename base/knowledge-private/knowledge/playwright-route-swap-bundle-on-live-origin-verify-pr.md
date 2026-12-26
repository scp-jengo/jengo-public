---
title: Verifying a frontend-only PR's actual build against a live authenticated session by swapping only its JS/CSS bundle via Playwright route interception
source: task 869ehd2cb (a client-platform, PR #963, review session)
type: pattern
date_integrated: 2026-08-12
tags: [headless-verification, playwright, route-interception, cookies, frontend, a client-platform, code-review]
relevance_to_jengo: a lighter-weight sibling to the same task's own local-static-serve+proxy pattern, specifically for REVIEW sessions that already hold live vault credentials and just need a fast, low-setup before/after contrast
---

# Verifying a frontend-only PR's actual build against a live authenticated session via bundle-swap route interception

## Core Claims

1. When reviewing a frontend-only PR whose acceptance test names one specific already-existing
   record on a live remote server, and you already have (or can get from vault) real login
   credentials for that server, you do not need to stand up any local server or proxy at all —
   Playwright's own `page.route()` can substitute the PR's locally-built JS/CSS bundle for the
   live site's bundle while every other request (login, `/api/*`, other assets) continues to hit
   the real server unmodified.
2. This works specifically because the app's own asset references are same-origin absolute paths
   (`/assets/<hash>.js`) baked into the server-rendered `index.html` — `page.route()` matches on
   the exact live URL the page already requests, so no rewriting of the page's own markup is
   needed; you are not proxying a different origin, you are answering ONE specific request
   differently while staying on the real origin the whole time.
3. Because the browser never leaves the real origin, the real `HttpOnly`/`Secure` session cookie
   set by a normal login POST is used natively for every subsequent request the swapped-in bundle
   makes — no CORS handling, no cookie-domain workaround, no proxy process to launch or kill.
4. This is a genuine substitute for cloning the PR into the live deployment: it answers "what
   would a reviewer see if this PR were already deployed to this exact server, right now" with no
   deploy, no server restart, and no risk to the shared test environment.

## Key Concepts

- **Bundle-swap, not API-proxy**: the sibling pattern in
  [[headless-verify-frontend-change-via-local-static-serve-same-origin-proxy-to-live-remote-api]]
  serves the *whole app* from a local origin and proxies `/api/*` calls out to the real host.
  This pattern instead keeps the browser on the *real* origin the whole time and only intercepts
  the 1-2 specific bundle file requests — fewer moving parts (no server to launch/kill, no PID
  tracking), at the cost of requiring the reviewer to already have valid interactive login
  credentials for that exact live host (the proxy pattern needs this too, for the login step, so
  this isn't actually a net-new requirement).
- **Two-pass technique**: capture a "before" pass first (log in, navigate, dump `page.inner_text
  ("body")` and/or screenshot) against the site completely unmodified — this is the strongest
  evidence the PR's target bug is real, not assumed. Then re-run with the route interception
  active for the "after" pass. A raw `page.inner_text("body")` dump is enough to diff by eye or
  by string search; a full-page screenshot is the stronger artifact when the acceptance criterion
  is visual/layout, not just presence of text.

## Architecture / Mechanism

```python
async def handle_js(route):
    with open(LOCAL_DIST_JS_PATH, "rb") as f:
        await route.fulfill(status=200, body=f.read(), content_type="application/javascript")

await page.goto("https://<live-host>/login", wait_until="networkidle")
await page.fill('input[type="text"]', username)
await page.fill('input[type="password"]', password)
await page.click('button[type="submit"]')

# Find the live page's OWN current bundle URLs first (curl the raw index.html —
# hashed filenames drift on every deploy, don't hardcode a name from memory):
#   curl -s https://<live-host>/ | grep -oE '(src|href)="[^"]*\.(js|css)"'
await page.route("**/assets/index-<live-hash>.js", handle_js)
await page.route("**/assets/index-<live-hash>.css", handle_css)

await page.goto("https://<live-host>/<target-route>", wait_until="networkidle")
```

The local JS/CSS bodies come from a normal `npm run build` of the PR branch (the same build you
already ran to check for compile errors) — `dist/assets/*.js`/`*.css`. No modification to the
bundle content itself; the whole technique is purely about which bytes answer which request.

## Implications for Jengo

- Add this as a second named option (alongside the local-static-serve+proxy pattern) in the
  Verification Gate decision tree for the specific case: **review session** (not implementation
  session), **frontend-only diff**, **live remote server names one exact record**, **vault
  already holds working login creds for that host**. Prefer this one when all four hold — it's
  strictly less setup.
- Always fetch the live `index.html`'s *current* bundle filenames right before intercepting —
  they are content-hashed and change on every deploy; a stale hash from a prior session's memory
  silently matches nothing and `page.route()` never fires, producing a false "after" that's
  actually still the unmodified live bundle (no error is raised — the request just falls through
  to the real server, which is easy to mistake for the fix "already being live").
- This produces exactly the same class of evidence the implementer's own local-proxy pattern
  does (a real before/after against the real record) — using it independently, from the review
  seat, is itself the falsification step: it doesn't just re-confirm the implementer's claim, it
  reproduces it from scratch with different tooling, which is stronger evidence than re-running
  the implementer's own script would be.

## Connections to Existing Knowledge

- Sibling/alternative to
  [[headless-verify-frontend-change-via-local-static-serve-same-origin-proxy-to-live-remote-api]]
  — same underlying problem (verify a frontend-only fix against one specific live remote record),
  different mechanism (route interception on the real origin vs. a local reverse-proxy origin).
- Same session, same task (869ehd2cb) as the sibling doc above — both belong to the
  `jengo-system-private/CLAUDE.md` `headless-verify-*` pattern family under "Browser MCP /
  Playwright".

## Actionable Takeaways

- In a review session with vault-available live credentials, reach for `page.route()` bundle-swap
  before setting up a local proxy server — it's fewer steps and nothing to clean up beyond the
  browser context itself.
- Always re-derive the live bundle's current hashed filenames from a fresh `curl` of `index.html`
  immediately before intercepting, never from memory or an earlier session's notes.
- Capture the "before" state first, unmodified, as part of the same script run — it's the
  evidence that the bug being fixed is real, not just that the fix looks plausible in isolation.
