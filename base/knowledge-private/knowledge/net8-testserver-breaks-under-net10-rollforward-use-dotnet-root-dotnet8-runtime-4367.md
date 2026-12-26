---
title: net8 integration tests on this host - TestServer fails under net10 roll-forward ("PipeWriter ... UnflushedBytes"); run them with DOTNET_ROOT=C:\dotnet8-runtime
source: JengoWork task 4367 (jengo-commerce), 2026-10-03
type: pattern
date_integrated: 2026-10-03
tags: [dotnet8, dotnet-roll-forward, webapplicationfactory, testserver, orchestration-host, integration-tests]
relevance_to_jengo: this host has no .NET 8 runtime in the shared install, so every net8 project hits this. The failure signature misleads (looks like a code bug) and the "partly green" result hides it.
---

# net8 tests on this host: roll-forward gives a misleading half-green run

## Core Claims

1. The orchestration host's shared install has only .NET 9 and 10 (SDK + runtimes). A `net8.0` test project runs only with `DOTNET_ROLL_FORWARD=Major`, and then **plain unit tests pass but every `WebApplicationFactory`/TestServer test fails** with
   `System.InvalidOperationException : The PipeWriter 'ResponseBodyPipeWriter' does not implement PipeWriter.UnflushedBytes` (thrown from `System.Text.Json` when a controller writes its JSON response). Cause: ASP.NET Core 8's TestHost response writer running against the .NET 10 `System.Text.Json`. It is an environment mismatch, not a bug in the code under test.
2. **The fix is to run on a real .NET 8 runtime, which already exists on this host at `C:\dotnet8-runtime`** (Microsoft.NETCore.App + Microsoft.AspNetCore.App 8.0.30, installed privately, see [[passwordmanager-apikey-scoping-regression-and-host-net8-gap-481]]). Recipe, verified on jengo-commerce (239/239):
   ```
   unset DOTNET_ROLL_FORWARD            # roll-forward must be OFF
   dotnet build <solution>              # the global SDK builds fine
   DOTNET_ROOT='C:\dotnet8-runtime' dotnet test <TestProject> --no-build
   ```
   vstest launches the test host with the muxer found through `DOTNET_ROOT`, so the tests really run on 8.0.30.
3. To run the app itself the same way: `Start-Process C:\dotnet8-runtime\dotnet.exe JengoX.Api.dll -WorkingDirectory <the bin\Debug\net8.0 folder> -PassThru` and keep the PID. The **working directory matters**: the content root is the cwd, so launching from another folder fails with `The configuration file 'appsettings.json' was not found ... expected C:\jengo\projects\appsettings.json`. Stop it with `Stop-Process -Id <pid>`, never by image name.
4. Config for such a run, or for a `WebApplicationFactory` test, can come from environment variables (`ConnectionStrings__Default`, `Commerce__AdminApiKey`) when `Program.cs` calls `AddEnvironmentVariables()` last: they beat `appsettings.Development.json`, which a `UseSetting` override would not. Set them in the factory constructor and restore them in `Dispose`. Related: [[aspnetcore-top-level-config-read-races-webapplicationfactory-override-3419]].

## How to apply

- Before trusting a red `dotnet test` on a net8 project here, check `dotnet --list-runtimes` vs `<TargetFramework>` and look for the `UnflushedBytes` signature. Before trusting a green one, check it was not run with roll-forward (non-HTTP tests pass either way, so a green unit-only run says nothing about the HTTP tests).
- Do not "fix" it by upgrading the test project's packages to 9.x: `Microsoft.AspNetCore.Mvc.Testing` 9.x does not target net8.0.
