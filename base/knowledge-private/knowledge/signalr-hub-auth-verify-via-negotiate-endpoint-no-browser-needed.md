---
title: Verifying SignalR Hub Authorization Needs No Browser — Test the /negotiate Endpoint Directly
source: Task 869ecnny3 (a client-platform, security audit 869eckpa0 finding C2 — AgentHub/ReportEditHub auth)
type: pattern
date_integrated: 2026-08-03
tags: [signalr, aspnetcore, authentication, verification, headless-orchestration, security]
relevance_to_jengo: Jengo runs headless (`--print`, non-interactive) orchestration sessions with no Browser MCP / Playwright tool available (see CLAUDE.md's headless-orchestration note). Security fixes that add `[Authorize]` to a SignalR hub look like they need a live browser or WebSocket client to prove — they don't.
---

# Verifying SignalR Hub Authorization Needs No Browser — Test the /negotiate Endpoint Directly

## Core Claims
1. SignalR's ASP.NET Core authorization pipeline is enforced at the HTTP `POST /hubs/{name}/negotiate` step, before any WebSocket/SSE/long-polling upgrade happens. `[Authorize]` on the hub class + `.RequireAuthorization()` on `MapHub<...>()` makes an unauthenticated `negotiate` request return `401` — the actual transport upgrade never gets a chance to matter.
2. This means a plain `curl -X POST http://localhost:<port>/hubs/<name>/negotiate?negotiateVersion=1` (no WebSocket library, no browser, no Playwright) is a complete, live, end-to-end proof of hub-level authorization — both the negative case (anonymous/garbage token → 401) and the positive case (valid JWT → 200 + a real negotiate payload with `connectionId`/`availableTransports`).
3. The task's own "how to test" section describing a browser/raw-WebSocket-client manual check is describing ONE way to verify this, not the only way. For a security-critical auth gate specifically, the negotiate-endpoint curl check is stronger evidence than a browser click-through, because it isolates the exact HTTP layer the fix touches instead of depending on an entire React app rendering correctly.

## Key Concepts
- **SignalR negotiate handshake**: before establishing the actual real-time transport, a SignalR client always does a plaintext `POST .../negotiate` first, to agree on transport + get a connection token. ASP.NET Core's authorization middleware runs on this request exactly like any other endpoint.
- **`access_token` query-string auth**: the SignalR JS client's `accessTokenFactory` sends the JWT as `?access_token=...` on both the negotiate call and the transport upgrade, because browsers can't set custom headers on the WebSocket handshake. So the same curl call that proves the negative case also proves the positive case once given a real token via that query param.

## Architecture / Mechanism
Confirmed directly on `a client.Registry.API` (a client-platform, task 869ecnny3, 2026-08-03):
1. Ran the API locally (`dotnet run --no-build`, `ASPNETCORE_URLS` pinned to an unused port) — no browser or frontend build needed at all for this check.
2. `curl -X POST http://localhost:5100/hubs/agent/negotiate?negotiateVersion=1` (no token) → `401`.
3. `curl -X POST ".../negotiate?negotiateVersion=1&access_token=garbage"` → still `401` (proves it's actually validating the token, not just checking presence).
4. Set `AdminSeed__Password` env var to get a real seeded admin, `POST /api/auth/login` to mint a real JWT, then `curl -X POST ".../negotiate?negotiateVersion=1&access_token=<realJWT>"` → `200` with `{"negotiateVersion":1,"connectionId":"...","availableTransports":[...]}`.
5. This directly proved the logged-in-user-sees-no-change requirement from the task's Definition of Done — the negotiate payload is the same shape a real connecting client would get.

## Implications for Jengo
When a security-critical fix is "require auth on a SignalR hub" and no Browser MCP/Playwright tool is available in a headless session:
1. Don't default to "implemented but unverified" / `feedback` status just because the task says "test with a browser" — check whether the actual thing being verified (an authorization gate) is testable at a lower layer first.
2. Running the affected API host locally and hitting its own negotiate endpoint with curl is cheap (no npm/frontend build needed), safe (isolated to a throwaway local process on an unused port), and gives stronger, more targeted evidence than a UI click-through for this specific class of fix.
3. On a shared host machine with many concurrent dotnet processes already running (this environment always has several), verify the exact PID before killing anything — match the full command line path (`Get-CimInstance Win32_Process -Filter ... | Select CommandLine`), never kill by port/name alone. A stray port match can belong to a completely unrelated service.

## Connections to Existing Knowledge
- Complements `jengo-system-private/CLAUDE.md`'s existing headless-orchestration Browser MCP note (transient Playwright install fallback) — that note is for when the thing being verified genuinely requires rendering the UI. This pattern is for when it doesn't: auth/authorization gates on any HTTP-negotiated endpoint (not just SignalR) are usually verifiable at the protocol layer directly.
- Same task also confirmed [[signalr-hub-auth-needs-jwt-querystring-reader-per-api-host]] (the Registry.API-specific missing-query-string-reader gap that refinement had already documented) — this doc covers the verification side, that one covers the implementation gap.
- [[headless-httponly-cookie-csrf-verify-via-curl-cookiejar-seeded-user]] — see the 2026-08-06 addendum below: this app's auth mechanism changed three days after this doc was written, and the two patterns now have to be combined for this specific app.

## Actionable Takeaways
- For any future "require login on this WebSocket/SignalR/real-time endpoint" security task, try the negotiate-endpoint curl check before concluding a browser is required.
- Generalizes beyond SignalR: any auth gate enforced by ASP.NET Core's authorization middleware on a well-known HTTP entry point (not just full page renders) can usually be proven live with curl + a locally-run instance, even in a fully headless session.

## Addendum (2026-08-06, task 869ecnny3 re-verification): the query-string-JWT half of this pattern went stale within days

Point 2 under Key Concepts above ("the SignalR JS client's `accessTokenFactory` sends the JWT as `?access_token=...`") described `a client-platform` as of 2026-08-03. Three days later, sibling task 869ecnnyb (merged after this doc was written) moved the app's client-side session entirely into an HttpOnly cookie — see [[headless-httponly-cookie-csrf-verify-via-curl-cookiejar-seeded-user]]. Concretely, on `develop` today:

- `POST /api/Auth/login` no longer returns a JWT in the response body at all (only `{"user": {...}}`) — the token is set exclusively via a `Set-Cookie: bi_session=...; httponly` header. **There is no raw JWT string left to mint and pass as `?access_token=`** the way step 4 of the Architecture section above did.
- `services/auth.js`'s `authStorage.getToken()` is now a hardcoded no-op returning `null` (kept only so old call sites don't throw). Both `signalr.js` and `reportEditHub.js` still wire `accessTokenFactory: () => authStorage.getToken()` into their `HubConnectionBuilder`s — this is dead code now, always sending a falsy token, and **that is fine**: it doesn't break anything, it just isn't what's actually authenticating the connection anymore.
- What actually authenticates a live hub connection today: the negotiate `POST` is same-origin, so the browser auto-attaches the `bi_session` httpOnly cookie the same way it would for any other `fetch`/XHR call; the CSRF header both hub builders already pass via `headers: csrfHeaders()` satisfies the double-submit check the same POST also enforces. **Without the CSRF header, negotiate returns `403 Missing or invalid CSRF token` even with a fully valid session cookie** — that 403 looks like an auth failure but is a completely separate check; don't misdiagnose it as the `[Authorize]`/`RequireAuthorization()` gate being broken.

Updated live-verification recipe for THIS app (superseding steps 3-4 of the Architecture section for any check against a real deployed environment rather than a fresh local instance): reuse the cookie-jar recipe from [[headless-httponly-cookie-csrf-verify-via-curl-cookiejar-seeded-user]] — `curl -c jar.txt POST /api/Auth/login`, then `curl -b jar.txt -H "X-CSRF-Token: <urllib.parse.unquote of the bi_csrf cookie value>" -d "" POST /hubs/<name>/negotiate?negotiateVersion=1` → `200` with a real `connectionId`. Anonymous (no jar) → `401`. Cookie present but no/wrong CSRF header → `403` (a distinct, expected check, not a bug).

**General lesson**: an auth-verification technique tied to a specific mechanism (query-string JWT, in this case) can go stale when a *different*, unrelated-looking task (a "move token out of localStorage" cleanup) changes how tokens are delivered app-wide. Before reusing a dated verification recipe, re-check that its assumed token-transport mechanism (response-body JWT vs. cookie, header vs. query string) still matches the current `develop` source — grep the actual login response shape and the relevant `services/*.js` file rather than trusting the doc's example commands verbatim.
