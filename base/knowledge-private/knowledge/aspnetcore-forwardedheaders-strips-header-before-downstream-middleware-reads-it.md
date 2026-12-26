---
title: ASP.NET Core UseForwardedHeaders() consumes X-Forwarded-* headers before any later middleware can read them — a proxy-detection check placed after it always sees "no proxy"
source: review of an internal ASP.NET Core service (daily agent-work summary), 2026-08-17
type: discovery
date_integrated: 2026-08-17
tags: [aspnetcore, middleware, auth, security, forwarded-headers]
relevance_to_jengo: any login gate that must distinguish "genuine local dev connection" from "proxied real visitor" can resolve that distinction to the wrong answer when it runs after forwarded-headers processing
---

# ASP.NET Core `UseForwardedHeaders()` strips the headers it processes — a later middleware's `ContainsKey("X-Forwarded-Proto")` check always sees `false`

## Core Claims

1. `Microsoft.AspNetCore.Builder.ForwardedHeadersExtensions.UseForwardedHeaders()` applies `X-Forwarded-For`/`-Proto`/`-Host` to `ctx.Connection.RemoteIpAddress`/`ctx.Request.Scheme`/`ctx.Request.Host`, then **removes those headers from the request** by default.
2. Any middleware registered *after* `UseForwardedHeaders()` that inspects `ctx.Request.Headers.ContainsKey("X-Forwarded-Proto")` (or any of the other forwarded headers) directly will **always see `false`**, even on a request that genuinely arrived with that header, regardless of `KnownProxies`/`KnownNetworks` configuration.
3. A "localhost bypass" middleware that grants trust when `!viaProxy && IPAddress.IsLoopback(remoteIp)`, with `viaProxy` computed from the raw header, is therefore broken whenever it is registered after `UseForwardedHeaders()`.
4. When the app sits behind a reverse proxy that reaches it over loopback (IIS out-of-process, nginx, a sidecar), every proxied request arrives with `RemoteIpAddress = <ip-address>`. Combined with claim 2, `viaProxy` is always `false`, so the bypass condition can be satisfied by proxied external traffic, not just by a genuine local connection.

## Key Concepts

- **Forwarded-headers consumption**: ASP.NET Core's `ForwardedHeadersMiddleware` is designed to be the single point that translates proxy-supplied headers into the canonical `HttpContext` properties (`RemoteIpAddress`, `Scheme`, `Host`). Downstream code is meant to read those canonical properties, never the raw headers again. Reading the raw header again is a misuse of the API, but it compiles and runs with no warning.
- **Loopback-as-proxy-hop ambiguity**: when a reverse proxy connects to the app process over `localhost`, `RemoteIpAddress` alone can never distinguish "a real remote client, proxied" from "a developer running curl on the same machine". That distinction can only come from the proxy headers, which `UseForwardedHeaders()` deletes before a naive downstream check can use it.

## Architecture / Mechanism

Verified empirically with a 12-line throwaway ASP.NET Core app reproducing the middleware config (`ForwardedHeaders = XForwardedFor | XForwardedProto | XForwardedHost`, empty `KnownNetworks`/`KnownProxies`):

```
curl -H "X-Forwarded-Proto: https" -H "X-Forwarded-Host: example.com" http://<ip-address>:PORT/
→ stillHasXForwardedProtoHeader=False; remoteIp=<ip-address>; scheme=https
```

`scheme=https` proves the header WAS received and processed; `stillHasXForwardedProtoHeader=False` proves it is gone from `ctx.Request.Headers` by the time a later middleware checks for it.

## Implications for Jengo

- Any future auth/access-control middleware for an ASP.NET Core app behind a reverse proxy must read `ctx.Connection.RemoteIpAddress`/`ctx.Request.Scheme` (the values `UseForwardedHeaders()` already normalized), never re-inspect the raw `X-Forwarded-*` headers after that middleware has run.
- If a "was this proxied" signal is genuinely needed later in the pipeline, capture it in a tiny middleware placed *before* `UseForwardedHeaders()`, stash it on `ctx.Items[...]`, and read it from there downstream.
- This is a class of bug worth grep-checking for in any ASP.NET Core app that both (a) calls `UseForwardedHeaders()` and (b) has any later middleware doing its own `Headers.ContainsKey("X-Forwarded-...")` check. Grep the whole file, not just the known call site: a second instance of the same anti-pattern was later found elsewhere in the same startup file (an OIDC ticket-received handler).

## Actionable Takeaways

- Core auth middleware changes get their own focused, reviewed PR rather than being fixed inline in an unrelated PR that surfaced them.
- When reviewing or writing ANY reverse-proxy-aware auth/bypass logic in ASP.NET Core, explicitly check middleware *order* relative to `UseForwardedHeaders()`, not just the logic itself in isolation.
