---
title: TaskManager dev server — --no-launch-profile also drops ASPNETCORE_ENVIRONMENT, silently disabling the dev-bypass
source: JengoWork task 3731 (Add a rename action for saved API keys)
type: pattern
date_integrated: 2026-09-19
tags: [taskmanager, aspnetcore, dotnet-run, launchsettings, dev-bypass, playwright, shared-host]
relevance_to_jengo: extends the existing seed-agent-key Playwright verification recipe for this repo with a port-conflict-avoidance step that has its own silent failure mode
---

# TaskManager dev server: `--no-launch-profile` drops `ASPNETCORE_ENVIRONMENT` too, not just the port

## Core claim

This orchestration host runs many concurrent sessions, each potentially spinning up a local
`TaskManager.Api` dev server. `Properties/launchSettings.json`'s only profile hardcodes
`"applicationUrl": "http://localhost:5230"` — a plain `dotnet run --urls "http://<ip-address>:<free
port>"` does NOT override this, because `dotnet run` applies the launch profile's
`applicationUrl` on top, and it wins, so the process still tries (and fails) to bind 5230 if
another session already holds it. The fix is `--no-launch-profile` alongside `--urls`, but
`--no-launch-profile` skips the ENTIRE profile, including its
`"environmentVariables": {"ASPNETCORE_ENVIRONMENT": "Development"}` block — the server then
boots in `Production` by default, and `Program.cs`'s `Auth:DevUser` bypass
(`builder.Environment.IsDevelopment() ? builder.Configuration["Auth:DevUser"] : null`) silently
evaluates to `null`. Nothing errors; every anonymous request just gets treated as unauthenticated
rather than the dev user, which — combined with the admin-mismatch gap this repo already has
(see `[[taskmanager-dev-bypass-admin-mismatch-seed-agent-key-3732]]`) — makes the whole
"is Development mode even active" question invisible until you actually check the startup log.

## Fix

Set `ASPNETCORE_ENVIRONMENT=Development` explicitly as its own env var alongside
`--no-launch-profile --urls`:

```bash
ASPNETCORE_ENVIRONMENT=Development nohup dotnet run --no-build -c Debug --no-launch-profile \
  --urls "http://<ip-address>:<free-port>" > server.log 2>&1 &
```

Confirm by grepping the startup log for `Hosting environment: Development` (not `Production`)
before trusting an `Auth:DevUser`/seeded-agent-key Playwright pass against that instance.

## Port-conflict discovery detail

`netstat -ano | grep <port> | grep LISTENING` finds the real PID bound to the port — bash's `$!`
after a `nohup ... &` backgrounding on this host reports the wrapper/shell PID, not the actual
`dotnet` child process, so `taskkill //F //PID $!` silently fails with "process not found" while
the real listener keeps running. This has been independently confirmed for jengo-agi's own
isolated-harness pattern too (see the `jengo-agi-isolated-harness-verify-without-booting-live-orchestrator`
knowledge doc) — treat "$! from a backgrounded dotnet process is unreliable on this host" as a
general rule, not repo-specific.

## Implications for Jengo

- Any future TaskManager task needing a local Playwright verification on this shared host should
  set `ASPNETCORE_ENVIRONMENT=Development` explicitly whenever `--no-launch-profile` is used to
  dodge a port conflict — the two almost always go together on this host given how many
  concurrent sessions exist.
- More generally: any repo whose `launchSettings.json` profile bundles environment variables
  alongside `applicationUrl` has the same trap — `--no-launch-profile` is not a pure port
  override, it is an all-or-nothing opt-out of the whole profile.

## Connections to existing knowledge

- [[taskmanager-dev-bypass-admin-mismatch-seed-agent-key-3732]] — the seed-agent-key +
  `extra_http_headers` recipe this session reused end-to-end for verifying the new
  `PUT /api/apikeys/{id}` rename endpoint (also admin-gated).
- [[taskmanager-develop-is-trunk-main-is-stale-deploy-line-reconciled-1135]] — this session
  independently re-confirmed develop is 13 commits ahead of main with zero reverse divergence;
  the worktree was first (incorrectly) allocated off `origin/main` and had to be rebuilt off
  `origin/develop` before implementing.
