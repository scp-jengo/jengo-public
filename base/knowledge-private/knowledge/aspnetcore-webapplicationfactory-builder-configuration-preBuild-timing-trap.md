---
name: aspnetcore-webapplicationfactory-builder-configuration-preBuild-timing-trap
description: A minimal-API Program.cs reading builder.Configuration before builder.Build() sees stale config under WebApplicationFactory<Program> tests, even though the same read works fine in production
metadata:
  type: project
---

Confirmed on Lango task 3208 (`Implement ISecretResolver so vault-coordinate secrets can actually
be resolved`, `<github-org>/lango`, PR #16): a new eager fail-fast config check
(`VaultSecretResolverOptions.Validate()`), added right after constructing the options object from
`builder.Configuration[...]` in `Program.cs`, broke 97 of 101 `Lango.Api.Tests` with "no vault API
key is configured" — even after adding the missing key to `LangoApiFactory`'s
`ConfigureAppConfiguration` in-memory collection.

**Root cause:** `WebApplicationFactory<TEntryPoint>` (used for minimal-API `Program.cs` via
`DeferredHostBuilder`/`HostFactoryResolver`) only merges a test's `ConfigureAppConfiguration`/
`ConfigureServices` callbacks into the builder at the moment `Program.cs` itself calls
`builder.Build()`. Any `builder.Configuration[...]` read that happens in top-level code BEFORE that
`Build()` call sees the configuration as it existed at `WebApplication.CreateBuilder(args)` time —
appsettings.json, environment variables, command-line args — but NOT the test factory's overrides.
Reads made via `app.Configuration` (or any `IConfiguration` resolved through DI) AFTER
`builder.Build()` DO see the fully-merged configuration, because DI's `IConfiguration` singleton is
wired as part of `Build()` itself.

This codebase had already independently hit and documented the same trap for a DIFFERENT config
key: `LangoApiFactory.cs`'s own comment on the `ApprovalTimeoutSweeper` registration says the
sweeper "is registered from the builder's own configuration, which is read before
ConfigureAppConfiguration runs, so `SweepEnabled=false` [set by the test] cannot prevent it" — their
workaround there was to remove the resulting `IHostedService` descriptor in `ConfigureServices`
instead of fixing the read. That comment was sitting right there and would have saved a debugging
cycle if read first.

**Fix used here:** don't read `builder.Configuration` directly for anything a test might need to
override. Move the read into a lazy DI factory (`builder.Services.AddSingleton(sp => new
XyzOptions { ... = sp.GetRequiredService<IConfiguration>()[...] })`), which always sees the final
configuration whenever it actually resolves. For a genuine "fail fast at startup" requirement (not
just "fail on first use"), force eager resolution once, explicitly, right after `var app =
builder.Build();` (e.g. `app.Services.GetRequiredService<ISecretResolver>();`) — this runs before
`await app.RunAsync()` in production and before any test sends its first request (since
`WebApplicationFactory.Services`/`.CreateClient()` triggers host startup), so both get the same
fail-fast guarantee with the same, always-correct configuration source.

**Generalizable rule:** in any minimal-API `Program.cs` under `WebApplicationFactory<Program>` test
coverage, treat `builder.Configuration[...]` reads in top-level code as reading PRE-TEST-OVERRIDE
config — safe only when the literal fallback already matches what tests want (as this repo's own
`Lango:Database:Provider` default of `"Sqlite"` happens to). Any read whose result feeds a
correctness- or startup-fail-fast-sensitive decision belongs behind DI (`IConfiguration` resolved
from `IServiceProvider`, not `WebApplicationBuilder.Configuration` directly) or after `Build()` via
`app.Configuration`.
