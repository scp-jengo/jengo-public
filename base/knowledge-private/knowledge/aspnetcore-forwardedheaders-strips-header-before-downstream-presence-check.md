---
title: ASP.NET Core UseForwardedHeaders strips the header it just processed — downstream presence checks always see false
source: task 869ejxa11 (jengo-agi, 2026-08-17), discovered as a side effect of verifying task 869ehc5qa
type: discovery
date_integrated: 2026-08-17
tags: [aspnetcore, security, auth-bypass, reverse-proxy, iis, kestrel, forwardedheaders]
relevance_to_jengo: jengo-agi itself runs behind IIS on this exact pattern; every other .NET app Jengo maintains behind a reverse proxy (a client Insights, IAM System, TaskManager, any future ASP.NET Core service) can carry the identical bug silently, since the code that has it reads as obviously correct on inspection.
---

# ASP.NET Core `UseForwardedHeaders` Strips The Header It Just Processed

## Core Claims

1. `ForwardedHeadersMiddleware` (`app.UseForwardedHeaders(...)`) applies `X-Forwarded-For` /
   `-Proto` / `-Host` to `ctx.Connection.RemoteIpAddress` / `ctx.Request.Scheme` / `ctx.Request.Host`
   and then **removes those headers from the request by default** (`ForwardedHeadersOptions.
   ForwardHeadersEnabled` processing consumes them — there is no opt-out for this without a
   custom middleware).
2. Any later middleware that does `ctx.Request.Headers.ContainsKey("X-Forwarded-Proto")` to
   detect "did this request come through the reverse proxy" always evaluates `false` — even
   for a request that genuinely came through the proxy and had the header set correctly.
3. This is not a rare edge case for an IIS/nginx-fronted Kestrel app: the proxy hop means
   `RemoteIpAddress` is *already* `<ip-address>` for every real visitor (the proxy→Kestrel leg is
   itself loopback). Any security check shaped like `!viaProxy && IsLoopback(ip)` — "allow
   bypass only for direct loopback access, not proxied access" — becomes unconditionally true
   for 100% of real traffic once the header-presence check silently breaks. The bypass logic
   itself is correct; only the "was this proxied" signal is wrong, and it fails *open*.
4. Separately, `ForwardedHeadersOptions.KnownNetworks`/`KnownProxies` gate whether the
   middleware trusts the immediate caller's forwarded headers at all. The framework default
   already restricts this to loopback. Explicitly overriding both to empty collections (a
   pattern that shows up when someone wants "just trust IIS, don't fuss with config") disables
   that restriction entirely — the middleware then trusts forwarded headers from **any**
   immediate caller. Combined with Kestrel commonly binding `<ip-address>` (not loopback-only) for
   an app that also needs LAN/tray access, this becomes a genuine spoofing vector: an off-box
   caller who reaches Kestrel directly (bypassing the reverse proxy entirely) can send
   `X-Forwarded-For: <ip-address>` to rewrite `RemoteIpAddress` to loopback and trigger the exact
   same "trusted local caller" bypass remotely.

## Architecture / Mechanism

Middleware order in the vulnerable pattern:
```
1. app.UseForwardedHeaders(...)   // reads + applies + STRIPS X-Forwarded-*
2. app.UseAuthentication() / UseAuthorization()
3. bypass-check middleware        // re-checks ContainsKey("X-Forwarded-Proto") — always false
```
The bug is invisible on inspection because step 3's check reads perfectly reasonable in
isolation ("if this wasn't proxied and it's loopback, trust it") — the break is purely about
*when* in the pipeline that information is still available, not the logic itself.

## Fix

Capture header-presence into `ctx.Items` in a tiny middleware inserted **before**
`UseForwardedHeaders` runs, then have the downstream check read the stashed flag instead of
the header directly:
```csharp
const string ViaProxyItemKey = "Jengo.ViaProxy";
app.Use((ctx, next) =>
{
    ctx.Items[ViaProxyItemKey] = ctx.Request.Headers.ContainsKey("X-Forwarded-Proto");
    return next();
});
app.UseForwardedHeaders(new ForwardedHeadersOptions { ... });
// ... later ...
var viaProxy = ctx.Items.TryGetValue(ViaProxyItemKey, out var flag) && flag is true;
```
For the `KnownProxies`/`KnownNetworks` spoofing gap: restrict to loopback explicitly
(`KnownProxies = { IPAddress.Loopback, IPAddress.IPv6Loopback }`) rather than leaving both
empty — this doesn't change behavior for real same-box proxy traffic (IIS always proxies to
Kestrel via `<ip-address>`) but stops an off-box caller's forwarded-header spoof from being
trusted at all.

## Implications for Jengo

- Any ASP.NET Core service Jengo builds or maintains behind IIS/nginx that has *any*
  auth-relevant logic reading `ctx.Request.Headers["X-Forwarded-*"]` downstream of
  `UseForwardedHeaders` should be treated as suspect until verified — the same silent-fail-open
  pattern can exist wherever this shape appears, and it will not show up in code review unless
  the reviewer specifically knows the header gets stripped.
- When auditing one task's auth code and finding this class of bug as a side effect (as
  happened here, discovered while verifying an unrelated feature task), the correct move is:
  do NOT fold the fix into the unrelated feature's PR — file it as its own critical task and
  give it a dedicated, carefully-reviewed PR. Auth middleware changes deserve isolated review;
  bundling them with feature work makes both harder to review correctly. (This is what task
  869ehc5qa's discoverer did, and what this fix task then executed on.)
- Verification technique worth reusing: build a minimal standalone repro app that copies the
  *exact* middleware pipeline (same `ForwardedHeadersOptions`, same ordering) rather than
  trying to boot the real multi-service app for a single middleware-ordering question. Both
  the original bug report and this fix's verification used this technique — it isolates the
  variable being tested and avoids the overhead/risk of running the real orchestrator (jengo-agi
  is itself the process driving ClickUp polling on this host, see
  `jengo-agi-isolated-harness-verify-without-booting-live-orchestrator.md`). To prove a
  spoofed-header claim needs a genuinely non-loopback caller, bind the repro to `<ip-address>` and
  connect via the box's real LAN IP rather than `<ip-address>` — a same-box `curl <ip-address>` can
  never produce a non-loopback `RemoteIpAddress`, so it can't test the `KnownProxies`
  restriction at all.

## Update 2026-08-17 — PR #89 reviewed and merged (task 869ejxa11)

The fix described above shipped as-is in PR #89 (squash-merged, commit `bec9d2e`), task moved
to `testing`. Review verification: checked out the exact PR commit in the pre-existing worktree,
`dotnet build` clean (0 errors/warnings, confirmed no test project exists in this repo), traced
the full middleware registration order to confirm the capture middleware is literally the first
thing registered after `builder.Build()` with no earlier short-circuit, and confirmed no semantic
conflict with sibling PR #88 (869ehc5qa, merged into develop between this branch's creation and
review — both touch `Program.cs` but in non-overlapping sections).

One correction/refinement to claim 4 above: whether `KnownNetworks = { }` / `KnownProxies = { }`
(C# empty-braces collection-initializer syntax) actually resulted in an *empty* trust list, or
was a no-op that left the framework's own pre-populated loopback defaults in place, is genuinely
ambiguous from the diff alone — `Prop = { ... }` in an object initializer is **always** a nested
collection initializer (`.Add()` calls against whatever the getter currently returns), **never**
an assignment, regardless of whether the property has a public setter. This matters less than it
sounds: the fix's approach (`KnownProxies = { IPAddress.Loopback, IPAddress.IPv6Loopback }`,
explicitly adding entries) is robust *regardless* of which interpretation was true beforehand,
because `KnownProxies.Count > 0` is what enables `ForwardedHeadersMiddleware`'s trust check
(`checkKnownIps`), and the explicit entries guarantee loopback is in the trusted set either way.
Worth remembering when reviewing similar diffs: don't infer emptiness from empty-braces syntax
alone on a collection-typed property — check what the framework default actually was, or (safer)
just confirm the *new* code explicitly adds the entries you want trusted.

## Connections to Existing Knowledge

- `jengo-agi-isolated-harness-verify-without-booting-live-orchestrator.md` — same "build a
  faithful minimal repro instead of booting the real app" verification technique.
- `signalr-hub-auth-verify-via-negotiate-endpoint-no-browser-needed.md` — same family of
  "auth gates are provable via HTTP semantics, no browser needed" verification pattern.

## Actionable Takeaways

- When reviewing or writing any reverse-proxy-fronted ASP.NET Core app's auth middleware,
  check explicitly: does anything downstream of `UseForwardedHeaders` read
  `ctx.Request.Headers["X-Forwarded-*"]` directly? If so, it is reading a header that has
  already been stripped and will observe `false`/absent unconditionally.
  - **Recheck warranted for** any other IIS-fronted ASP.NET Core service not yet checked for
    this specific pattern. Grep `UseForwardedHeaders` + downstream `Headers.ContainsKey("X-Forwarded`/
    `Headers["X-Forwarded` in each repo's `Program.cs`/`Startup.cs` before assuming they're
    clean.
- Never leave `ForwardedHeadersOptions.KnownNetworks`/`KnownProxies` both explicitly empty on
  a Kestrel instance that binds anything wider than loopback (`<ip-address>`, a specific NIC IP) —
  that combination disables the framework's built-in anti-spoofing protection entirely.
