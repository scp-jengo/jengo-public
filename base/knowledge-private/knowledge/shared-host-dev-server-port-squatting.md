---
title: Shared orchestration host — well-known dev ports are squatted or blocked
source: 2026-07-31 task 869ebn5ar (a client Insights book catalog)
type: pattern
date_integrated: 2026-07-31
tags: [orchestration, verification, dev-server, port-conflict, shared-host, windows]
relevance_to_jengo: Live verification (running a local .NET/Vite dev server to smoke-test a change before moving a task to review) runs on the same shared Windows box as other Jengo infrastructure. Well-known ports collide with services that have nothing to do with the task.
---

# Shared orchestration host — well-known dev ports are squatted or blocked

## Core Claims
1. Port 5100 on this box is intermittently owned by `JengoVPS.exe`, an unrelated system service — not by whatever `dotnet run` process a session just started. `netstat`/`Get-NetTCPConnection` showing `LISTENING` on a port a session just tried to bind does not prove that session's process is what's actually answering requests there.
2. Port 5000 on this box throws `SocketException 10013` ("access forbidden by its access permissions") on bind — a Windows-level excluded/reserved port range, not an application bug. This is the port a a client-platform frontend's `vite.config.js` dev proxy hardcodes as its target by default.
3. Symptom of #1 specifically: a `curl` to a route that is genuinely `[AllowAnonymous]` in the app's own code returned `401 Unauthorized` — which looked exactly like a real auth bug in the freshly-written controller until cross-checked against `Get-NetTCPConnection -LocalPort <port>`, which showed the listening PID was `JengoVPS.exe`, not the `a client.Registry.API.exe` process just started. The 401 was coming from a different, unrelated service, not from the code under test.

## Mechanism
- This is a shared host: multiple Jengo orchestration sessions, plus standing infrastructure like JengoVPS, run concurrently on one Windows machine.
- `dotnet run` (no `--launch-profile` override) still reads `applicationUrl` from `Properties/launchSettings.json` by default and can silently override an `ASPNETCORE_URLS` env var — so a session believing it picked a safe port may still land back on a project's hardcoded default (e.g. 5100 for a client-platform's Registry API).
- Windows' dynamic/reserved port exclusion ranges (`netsh interface ipv4 show excludedportrange tcp`) can make an arbitrary well-known port (5000 was hit here) permission-denied for bind, independent of anything else running.

## Implications for Jengo
- Before trusting a live verification response as coming from your own freshly-built code, confirm the actual owning process: `Get-NetTCPConnection -LocalPort <port> | Select OwningProcess` (PowerShell) then `tasklist //FI "PID eq <pid>"`. Don't infer ownership from `netstat` alone right after your own launch — a stale or unrelated process can already hold the port.
- Never `taskkill` an unfamiliar process found this way (e.g. `JengoVPS.exe`) — it may be load-bearing shared infrastructure for other sessions. Route around it instead: pick a distinctly unusual high port (this session used 47812) for the ad-hoc dev server.
- Pass `--no-launch-profile` to `dotnet run` when you need `ASPNETCORE_URLS` to actually take effect instead of the project's `launchSettings.json` default.
- If a frontend's dev proxy config (`vite.config.js`) hardcodes a target port, it's fine to temporarily edit it to point at your ad-hoc backend port for a one-off Playwright verification pass — just revert the edit before committing (confirm with `git status`/`git diff` that the file shows no diff pre-commit).

## Connections to Existing Knowledge
- Sibling to [[concurrent-agent-tmp-collisions]] — same root cause class (shared host, multiple concurrent actors, generic/well-known resource names collide), different resource type (TCP ports vs. temp files) and different failure signature (misleading real-looking HTTP response vs. silent file corruption).

## Actionable Takeaways
1. For any live/local API verification on this host, pick an unusual explicit port (5-digit, not a common default like 5000/5100/8080) via `ASPNETCORE_URLS`/`VITE`-equivalent, and pass `--no-launch-profile` for .NET apps.
2. Verify port ownership via `Get-NetTCPConnection` + `tasklist` before trusting a response, especially if a response looks subtly wrong (e.g. an anonymous route returning 401).
3. Never kill an unrecognized process found squatting a port on this host — work around it, don't remove it.
