---
title: ASP.NET Core OIDC callback-failure handling can be tested (and fixed) without a live IdP
source: JengoWork task 1603 (taskmanager, OIDC "nette melding i.p.v. kale 500")
type: pattern
date_integrated: 2026-09-07
tags: [oidc, aspnetcore, testing, taskmanager, authentication, webapplicationfactory]
relevance_to_jengo: Program.cs's own comment says taskmanager's OIDC config is "same working config as jengo-agi" — this technique (both the fix shape and the test-without-a-live-IAM approach) generalizes directly to jengo-agi and any other ASP.NET Core app on the same IAM-at-<dev-host> pattern.
---

# OIDC remote-failure handling: one event covers every callback failure, and it's testable offline

## Core Claims

1. **`OpenIdConnectEvents.OnRemoteFailure` catches every failure mode of the OIDC callback,
   not just one.** ASP.NET Core's `RemoteAuthenticationHandler<TOptions>.HandleRequestAsync`
   wraps the entire `HandleRemoteAuthenticateAsync()` call (which does state/nonce validation,
   correlation-cookie checks, and the code/token exchange) in a blanket try/catch, and routes
   *any* exception or `Fail` result — a missing `state` param, an unprotectable `state` (lost
   correlation cookie, e.g. after an app restart mid-login), or even a metadata/network
   failure during token exchange — through the same `Events.RemoteFailure` call. One handler
   (`ctx.HandleResponse()` + redirect) fixes a "kale 500 on /signin-oidc" bug for every one of
   those causes at once; there is no need to special-case "no state" vs. "bad state" vs.
   "network error during exchange".
2. **You do not need a live/mock IdP to test this.** A GET to the callback path
   (`/signin-oidc`) with no query params, or with a `code`/`state` pair the app never issued,
   fails during state/correlation validation *before* the handler ever needs to fetch OIDC
   discovery metadata from the Authority. So a test `WebApplicationFactory` with the real
   `AddOpenIdConnect` registered and a syntactically-valid-but-unreachable `Authority` (e.g.
   `https://oidc-test-authority.invalid/auth`) is sufficient to exercise and assert on the
   failure path — no network access, no fake IdP server.
3. **taskmanager's own test factories all bypass real OIDC entirely.** Every existing
   `WebApplicationFactory<Program>` subclass in `TaskManager.Api.Tests` sets `Auth:DevUser` (or
   inherits `appsettings.Development.json`'s hardcoded `"the owner"` default), which makes
   `Program.cs`'s `devUser` non-null and skips `AddOpenIdConnect` registration altogether — so
   `/signin-oidc` isn't even a recognized endpoint in any of those hosts (it 404s via the SPA
   fallback, not 500 or redirect). Testing anything OIDC-specific needs a *new*, dedicated
   factory that deliberately avoids the dev-bypass.

## Mechanism

- `builder.Environment.IsDevelopment()` is true whenever `ASPNETCORE_ENVIRONMENT=Development`
  (the default for `WebApplicationFactory` unless overridden), and
  `TaskManager.Api/appsettings.Development.json` hardcodes `Auth:DevUser = "the owner"` — so even
  a test factory that never explicitly sets `Auth:DevUser` in its own in-memory config still
  gets a non-null `devUser` if it stays in the Development environment. The only way to
  guarantee the real OIDC handler registers is `builder.UseEnvironment("Production")` (or any
  non-Development name), which skips loading `appsettings.Development.json` entirely and makes
  `IsDevelopment()` false regardless of the `Auth:DevUser` key's value.
- `dotnet run` (as opposed to running the built `.dll` directly) silently ignores
  `ASPNETCORE_ENVIRONMENT`/`ASPNETCORE_URLS` passed as shell env vars and reapplies the default
  `launchSettings.json` profile's values instead (`Development`, port 5230 for this repo — see
  [[taskmanager-dotnet-run-launchsettings-port-5230-override]]). For a live manual verification
  that needs a non-default environment or port, run `dotnet <path-to-built.dll>` directly (after
  a normal `dotnet build`), never `dotnet run`.

## Connections to Existing Knowledge

- [[taskmanager-dotnet-run-launchsettings-port-5230-override]] — the `dotnet run` env-var
  override gotcha hit while setting up this session's live verification server.
- [[dotnet-run-background-pid-mismatch-and-gitbash-python-path-gotchas]] — even running the
  built `.dll` directly still spawns a process tree where `$!` isn't the actual listening PID;
  resolve the real PID via the port (`netstat -ano | grep :<port>` / `Get-NetTCPConnection`)
  before killing.
- [[taskmanager-develop-is-trunk-main-is-stale-deploy-line-reconciled-1135]] — same repo,
  confirms `develop` (not `main`) is the correct PR base.

## Actionable Takeaways

1. To add or verify any OIDC-callback-path behavior (failure handling, claim mapping on
   success, etc.) in an ASP.NET Core app using this `AddOpenIdConnect` + dev-bypass pattern:
   write a dedicated `WebApplicationFactory` subclass with `builder.UseEnvironment("Production")`
   (skips the dev-bypass and its `appsettings.Development.json` default) and a bogus/unreachable
   `Auth:Authority` — no live IdP needed for failure-path tests.
2. One `OnRemoteFailure` handler is sufficient defense-in-depth for "any OIDC callback error
   crashes the app" bugs — don't try to enumerate/special-case individual failure causes
   (missing state vs. bad state vs. network error); they all funnel through the same event.
3. For a manual/live curl verification of a non-default `ASPNETCORE_ENVIRONMENT` or port on
   this repo, run the built DLL directly (`dotnet bin/Debug/net10.0/TaskManager.Api.dll` with
   env vars set), not `dotnet run` — the latter's launchSettings override defeats the env vars
   silently rather than erroring.
