---
title: UseForwardedHeaders() consumes X-Forwarded-* before later middleware can read them
type: pattern
tags: [aspnetcore, middleware, auth, security, forwarded-headers]
---

# UseForwardedHeaders() strips the headers it processes

## Core claims

1. `UseForwardedHeaders()` applies `X-Forwarded-For/-Proto/-Host` to `RemoteIpAddress`, `Request.Scheme` and `Request.Host`, then removes those headers from the request by default.
2. Middleware registered after it that checks `Headers.ContainsKey("X-Forwarded-Proto")` always sees false, even for a request that arrived with the header.
3. A "localhost bypass" that grants trust when `!viaProxy && IsLoopback(remoteIp)`, with `viaProxy` computed from the raw header, is therefore broken. Behind a reverse proxy that reaches the app over loopback every request has `RemoteIpAddress = 127.0.0.1`, so proxied external traffic can satisfy the bypass.

Verified with a 12-line throwaway app: with the header sent, the scheme became `https` (header processed) while the header was no longer present on the request.

## Rules

- Downstream code must read the canonical properties (`RemoteIpAddress`, `Scheme`, `Host`), never the raw forwarded headers.
- If a "was this proxied" signal is needed later, capture it in a small middleware placed before `UseForwardedHeaders()`, store it in `ctx.Items`, and read it there.
- When reviewing reverse-proxy-aware auth logic, check middleware order, and grep the whole startup file: the same anti-pattern may appear elsewhere (for example in an OIDC event handler).
- Give core auth middleware changes their own focused PR.
