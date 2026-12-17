---
title: "dotnet run" silently ignores an ASPNETCORE_URLS env var when a launch profile exists
type: pattern
tags: [dotnet, aspnetcore, verification, testing]
---

# `dotnet run` and launchSettings.json beat ASPNETCORE_URLS

## Core claims

1. `ASPNETCORE_URLS=http://localhost:5756 dotnet run` does not bind to port 5756 when `Properties/launchSettings.json` has a profile with a different `applicationUrl`. The profile wins with no warning. Confirmed live: the log said "Now listening on" the profile's port.
2. This is `dotnet run` behavior, not Kestrel: `dotnet run` auto-selects the first launch profile and applies its `applicationUrl` and `environmentVariables` over the inherited environment.
3. Other environment overrides (for example a connection-string variable) are unaffected; only URL binding goes through the profile.

## Why it matters

A session that picks an "own port" for an isolated verification instance on a shared host, and assumes it took effect, may test against the wrong port or race another session for the default one. The latter fails loudly ("address already in use") but is easy to misdiagnose as a stale process.

## Rules

Use `dotnet run --no-build --urls http://localhost:<port>` (this wins over the profile) or `--no-launch-profile`, and always confirm the bound port from the startup log or `netstat` before curling or driving a browser. For the same reason, find the real PID via `netstat`, not the shell's `$!`.
