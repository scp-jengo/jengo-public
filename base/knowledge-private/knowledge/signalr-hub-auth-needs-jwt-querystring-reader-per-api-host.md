---
title: SignalR Hub Auth Requires a Query-String JWT Reader Per API Host, Not Just [Authorize]
source: Refinement of a client Insights ClickUp task 869ecnny3 (security audit finding C2, from audit task 869eckpa0)
type: discovery
date_integrated: 2026-08-01
tags: [a client-insights, signalr, jwt, authentication, security, aspnetcore, websocket]
relevance_to_jengo: Jengo refines and implements security-fix tickets across multiple ASP.NET Core API hosts in this codebase; missing this wiring step would ship a fix that silently breaks authenticated users instead of just blocking anonymous ones.
---

# SignalR Hub Auth Requires a Query-String JWT Reader Per API Host, Not Just [Authorize]

## Core Claims
1. Adding `[Authorize]` to a SignalR hub class and `.RequireAuthorization()` to its `MapHub<...>()` registration is necessary but not sufficient for JWT-bearer-authenticated ASP.NET Core APIs — the JWT bearer handler also needs a `JwtBearerEvents.OnMessageReceived` callback that reads the token from the `access_token` query-string parameter for `/hubs` paths.
2. Browsers cannot set custom headers (like `Authorization: Bearer ...`) on the initial WebSocket handshake, so a SignalR JS client configured with `accessTokenFactory` sends the token as a query-string parameter instead — the default `Authorization` header pipeline never sees it.
3. In a multi-host solution (3 ASP.NET Core hosts, all exposing SignalR hubs), 2 of the 3 hosts already had this `OnMessageReceived` handler wired (for unrelated earlier work), but the host that maps the hubs, including the one gating a paid feature, was missing it entirely.
4. Security audit 869eckpa0 (finding C2) correctly identified the missing `[Authorize]`/`.RequireAuthorization()` and the missing frontend `accessTokenFactory`, but did NOT catch this third gap — it's invisible to a static/read-only review and only manifests as a runtime symptom (logged-in users get 401'd on hub connect) once the other two pieces are already fixed.

## Key Concepts
- **JwtBearerEvents.OnMessageReceived**: ASP.NET Core JWT bearer middleware extension point that runs before standard token extraction; used to redirect where the middleware looks for the token.
- **SignalR access_token convention**: the SignalR JS client's `accessTokenFactory` option makes the client append the resolved token as `?access_token=...` on the connection URL — documented `@microsoft/signalr` behavior, not a workaround, specifically because of the WebSocket header limitation above.

## Key Relations
- `[Authorize]` on the hub + `.RequireAuthorization()` on `MapHub` enables the *authorization* check (is this user allowed).
- `OnMessageReceived` reading `access_token` from the query string enables *authentication* itself to succeed for a WebSocket connection (is there a valid token at all) — without it, authorization has nothing to authorize against, and even a correctly logged-in user is rejected.
- These are two independent, both-required pieces. Findings/fixes for "unauthenticated hub" tend to name only the first.

## Architecture / Mechanism
Confirmed directly in source (2026-08-01):
- Two hosts configure `AddJwtBearer(...).Events.OnMessageReceived` to pull `context.Request.Query["access_token"]` into `context.Token` when `path.StartsWithSegments("/hubs")`.
- The third host configures `AddJwtBearer(...)` with only an `OnChallenge` handler (for MCP OAuth resource-metadata responses), with no `OnMessageReceived` at all, despite being the host that maps the hubs.

## Implications for Jengo
When refining or implementing a "require auth on this hub/websocket endpoint" fix in an ASP.NET Core + SignalR codebase with multiple API hosts:
1. Don't assume every host configures JWT bearer auth identically just because they share the middleware. Check each host's `AddJwtBearer` block individually for the `OnMessageReceived` handler.
2. When one host already has the query-string-token pattern (often added for an earlier, unrelated hub), treat its absence in a sibling host as a real gap to fix in the same PR, not something to leave unverified.
3. Say so explicitly in the ClickUp technical notes / PR description, so whoever implements or reviews tests actual logged-in-user hub connectivity — not just "anonymous is now rejected." The anonymous-rejected check passes even when this gap silently breaks the logged-in case.

## Connections to Existing Knowledge
- Same family as [[cors-etag-exposed-headers-required-for-cross-origin-if-match]] — a fix that looked complete per the stated symptom but needed one more unstated wiring step to actually work end-to-end.
- Same family as [[implementation-time-architecture-discovery-diverged-repo-false-structure-conclusion]] — gaps found only by reading the actual current source, not by trusting a prior document's description of it.

## Actionable Takeaways
- Any future work on SignalR hub auth in a multi-host solution must add the `OnMessageReceived` query-string handler on every host, mirroring the hosts that already have it; copying `[Authorize]` alone is not done.
- When refining audit-derived security tickets, read the actual current source of every file the audit names, even when the finding text sounds complete. Audits are point-in-time text; the codebase can have adjacent gaps the audit's method couldn't surface.
