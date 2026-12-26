---
title: A backgrounded `vite` dev server's netstat-listening PID is not its top-level process — killing only that PID leaves an esbuild service child alive, blocking worktree removal
source: JengoWork task 453 (Coaching Platform board 8, <github-org>/coachingplatform PR #9)
type: gotcha
date_integrated: 2026-08-16
tags: [vite, esbuild, windows, worktree-cleanup, playwright, verification-gate]
relevance_to_jengo: recurs any time a session backgrounds `npx vite` (dev server, not `vite build`) for local Playwright verification and then tries to remove the worktree afterward
---

# vite dev server leaves a live esbuild service process after killing only the netstat-listed PID

## Core Claims
1. Starting `npx vite --port N` in the background (`nohup ... &`) and then finding its PID via
   `netstat -ano | grep :<port> | grep LISTENING` does NOT reliably give the top-level process.
   In this session, `netstat` surfaced two node PIDs bound to the port (ipv4/ipv6 dual-stack), but
   a THIRD node PID (the actual `vite.js` CLI process, spawned by `npx`) was never listed by
   `netstat` at all — it doesn't itself bind the port, its child does. Killing only the
   netstat-listed PIDs leaves this parent alive.
2. That surviving parent keeps its own `esbuild.exe --service=...` child process alive too (Vite's
   dev-server dependency pre-bundler runs esbuild as a long-lived service, not a one-shot call, even
   after the visible dev-server request/response cycle looks idle).
3. Both surviving processes hold open file handles inside the worktree's `frontend/` directory.
   `git worktree remove --force` fails with `error: failed to delete '<path>': Invalid argument`,
   and a follow-up `rm -rf` fails with `Device or resource busy` on the exact subdirectory
   (`frontend`) those processes have open — with no indication from either error message of which
   process is the culprit.
4. Locate the real owner via PowerShell, filtering by command line for the worktree path (netstat
   only gives PID+port, not command line; `tasklist` only gives PID+image name, also not enough to
   distinguish "my worktree's vite" from any other concurrent session's node/esbuild processes on
   this shared host):
   ```powershell
   Get-CimInstance Win32_Process -Filter "Name='esbuild.exe' OR Name='node.exe'" |
     Select-Object ProcessId, CommandLine |
     Where-Object { $_.CommandLine -like '*<worktree-path-fragment>*' }
   ```
   Kill each returned PID individually (`taskkill //F //PID <n>`) — never by image name, since this
   host runs many concurrent sessions' own node/dotnet/esbuild processes (Zero-Tolerance-adjacent
   rule already covers "never kill by image name" for exactly this multi-tenant-host reason).

## Implications for Jengo
The existing VERIFICATION GATE guidance ("capture its specific PID at launch and kill only that
PID when done") is necessary but not sufficient for a `vite` DEV server (as opposed to `vite
build`, which is one-shot and exits cleanly) — the PID captured from a port-based
`netstat`/`Get-NetTCPConnection` lookup can be a child of the process that actually needs killing,
and that process family can itself spawn further persistent children (esbuild's service mode).
When worktree removal fails with a locked-file error immediately after a background dev-server
session, don't assume the process is already dead just because the PID you tracked is gone — do
the `Win32_Process`/`CommandLine` sweep before escalating to any broader (and rule-violating)
kill-by-image-name shortcut.

## Connections to Existing Knowledge
Same repo/board as [[coachingplatform-local-verification-basename-and-api-prefix-407]] (which
documents the companion issue — this repo's Vite `base` is hardcoded to `/coaching/`, so a plain
local `vite`+`dotnet run` pairing silently fails branding/API fetches unless you either rewrite
routes in Playwright or, as done in this session, rebuild once with `YYS_BASE=/` — set via
PowerShell, never Bash/MSYS, per `vite.config.ts`'s own comment — against a single `dotnet run`
static file server). Extends the general "kill by specific PID, never by image name" rule already
established for shared-host verification servers.
