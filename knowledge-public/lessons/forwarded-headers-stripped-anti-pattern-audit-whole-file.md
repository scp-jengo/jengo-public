---
title: X-Forwarded-* anti-pattern recurs: audit the whole file, not just the cited line
type: pattern
---

# X-Forwarded-* anti-pattern recurs: audit the whole file, not just the cited line

In an ASP.NET Core app, `app.UseForwardedHeaders()` applies `X-Forwarded-Host` and `X-Forwarded-Proto` and then strips them from the request. Any later middleware or auth event that checks `ctx.Request.Headers.ContainsKey("X-Forwarded-Host")` directly always evaluates false in production behind a proxy, silently disabling whatever it gated.

The same bug was independently found and fixed four times in one file (an OIDC ticket-received handler, a localhost-bypass middleware, an auth-gate redirect fix-up, and cookie-path scoping), each reported as an isolated symptom (wrong redirect target, a bypass applying to the wrong requests, a redirect landing on the domain root). Nobody grepped the whole file until the third fix.

Correct fix, every time: capture `ctx.Items[ViaProxyKey] = ctx.Request.Headers.ContainsKey("X-Forwarded-Proto")` in a middleware registered before `UseForwardedHeaders()`, and have every downstream consumer read that item instead of the header.

Process lesson: when fixing the Nth occurrence of an anti-pattern, grep the whole file (and the repo) for its literal signature before touching only the cited line. If the task limits the diff to the cited spot, file the other occurrences as a separate follow-up rather than silently folding them in.
