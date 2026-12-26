---
title: "dotnet run" silently ignores an ASPNETCORE_URLS env var when a launch profile exists
source: TaskManager repo, JengoWork task 756 (Batch Review lane dropdown), 2026-08-28
type: pattern
date_integrated: 2026-08-28
tags: [dotnet, aspnetcore, verification, headless-orchestration, taskmanager]
relevance_to_jengo: this repo's AGENT_PROGRESS.md convention ("own port 5xyz, own throwaway sqlite db") for isolated verification instances assumes ASPNETCORE_URLS reliably picks the port — it doesn't, under `dotnet run`
---

# "dotnet run" silently ignores an ASPNETCORE_URLS env var when a launch profile exists

## Core Claims

1. `ASPNETCORE_URLS=http://localhost:5756 dotnet run` does NOT bind to port 5756 when the
   project has a `Properties/launchSettings.json` with a profile whose `applicationUrl` sets
   a different port — the launch profile wins, with zero warning or error.
2. `TaskManager.Api/Properties/launchSettings.json` hardcodes `"applicationUrl":
   "http://localhost:5230"` on its only profile ("http"). Confirmed live: an inline
   `ASPNETCORE_URLS=http://localhost:5756` env var was set before `dotnet run --no-build`,
   the server logged `Now listening on: http://localhost:5230` — the requested port was
   silently discarded.
3. This is a `dotnet run`-specific behavior, not an ASP.NET Core / Kestrel one — Kestrel
   itself honors `ASPNETCORE_URLS` correctly; `dotnet run` applies the active launch
   profile's `environmentVariables`/`applicationUrl` as part of its own process setup,
   which takes precedence over env vars set in the invoking shell.

## Key Concepts

- **Launch profile precedence** — `dotnet run` with no `--launch-profile`/`--no-launch-profile`
  flag auto-selects the first profile in `launchSettings.json` and applies its
  `applicationUrl` (and any `environmentVariables`) on top of the inherited shell
  environment, not merged/overridden by it.
- **This repo's isolation convention** — many `AGENT_PROGRESS.md` entries in `taskmanager`
  (tasks 462, 465, 469, 477, 626, 627, 358, 849, 472, …) describe spinning up "an isolated
  local dev instance (own port 5xyz, own throwaway sqlite db)" for real Playwright
  verification. The intent is per-session port isolation on a shared multi-writer host
  where several concurrent orchestration sessions may be running their own dev instances
  at once.

## Key Relations

- A session that sets `ASPNETCORE_URLS` (or the `ConnectionStrings__Default` DB override,
  which DOES work — only the URL is affected) and assumes it landed, without checking
  `netstat`/the startup log line, can silently verify against the WRONG port — either its
  own request timing out against a dead port while a concurrent session's instance
  (coincidentally also on 5230) intercepts nothing, or two sessions racing for the same
  5230 port outright (whichever binds first wins; the second's `dotnet run` fails to bind
  with a clear "address already in use" error — loud, but easy to misdiagnose as "another
  session left a stale process behind" rather than "my own port request was ignored").

## Implications for Jengo

- Before trusting any deliberately-chosen "own port" for isolation in this repo (or any
  repo with a `launchSettings.json`), either:
  1. Pass `--no-launch-profile` to `dotnet run` (env vars then apply normally), or
  2. Pass the port directly as a CLI arg: `dotnet run --no-build --urls
     http://localhost:5756` (this DOES win over the launch profile), or
  3. Confirm the actual bound port via `netstat -ano | grep LISTENING` (or read the
     startup log's "Now listening on:" line) before running any subsequent curl/Playwright
     step — never assume the requested port took effect.
- The `ConnectionStrings__Default` env var override for pointing at a throwaway sqlite file
  is unaffected by this — only URL binding goes through the launch profile.

## Connections to Existing Knowledge

- `[[taskmanager-batchreview-lane-dropdown-756-mirrors-462]]` — the task this was found
  during.
- `[[headless-orchestration-no-browser-mcp-transient-playwright-install]]` — the broader
  pattern of standing up an isolated local instance for real browser verification when no
  MCP browser tool is available; this note is a port-binding correction to that pattern
  specific to repos using `dotnet run` with a launch profile.

## Actionable Takeaways

- In `taskmanager` specifically: use `dotnet run --no-build --urls http://localhost:<port>`
  (not a bare `ASPNETCORE_URLS=...` env var prefix) for any future isolated verification
  instance, and always confirm the actual listening port via `netstat` before curling it —
  this session's own PID-kill step needed the same `netstat`-derived PID lookup for exactly
  this reason (bash's `$!` also didn't match the real listening process).
