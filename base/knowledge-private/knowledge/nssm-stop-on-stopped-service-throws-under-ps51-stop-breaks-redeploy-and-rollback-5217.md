---
title: A deploy script that was only run once on a fresh server - `nssm stop <stopped svc> 2>&1` throws under PS 5.1 + ErrorActionPreference=Stop, which breaks the redeploy path and the rollback it ships
source: task 5217 review (jengo-listings PR #9), 2026-10-12
type: pattern
date_integrated: 2026-10-12
tags: [nssm, powershell-5.1, erroractionpreference, deploy, rollback, review, jengo-listings]
relevance_to_jengo: any reviewed PR that installs/updates a Windows service from a PowerShell script run by `powershell -File` on Server 2022
---

# What was found
- PR #9 added `install_api_service()` to deploy.py: an uploaded `.ps1` (`$ErrorActionPreference = 'Stop'`) that creates or updates the NSSM service
  `jengo-listings-api`, with a `Rollback` function. It was verified live once, on a server where the service did not exist yet; server state was correct.
- `& $nssm stop $svc 2>&1 | Out-Null` is in two places: the "service already exists" branch and the first line of `Rollback`.
  In Windows PowerShell 5.1 each stderr line of a native command becomes an ErrorRecord when `2>&1` is used, and under `Stop` it is a terminating
  NativeCommandError. nssm writes `<svc>: STOP: The service has not been started.` to stderr when the service is not running.
- `deploy_service()` runs `Stop-Service` first, so on EVERY redeploy the service is stopped when the script reaches `nssm stop`: the script exits 1 before
  `nssm set` / `Start-Service`, the API stays down, and Python raises `RuntimeError("install_api_service failed: ")` with an empty message (stderr unread).
  `Rollback` has the same line, so for a service that is not Running it aborts before `nssm remove` and before re-enabling the old scheduled task.
  `Start-Service` outside a try/catch also bypasses Rollback (it throws on start timeout and ends the script).
- Reproduced locally in 2 minutes with a throwaway service (`nssm install r5217probe cmd.exe`, never started, then the exact if/else from the script,
  run with `powershell -File`): exit code 1, the line after it never ran. Removed the probe service afterwards (`nssm remove <svc> confirm`).

# How to check this in review (cheap)
1. Grep an uploaded/embedded `.ps1` for `2>&1` and `$ErrorActionPreference = 'Stop'` together. Any native call (nssm, sc.exe, schtasks) in that script can throw.
2. Ask "what state is the thing in when this line runs on the SECOND run?" - the first-run path is the one the author tested; the update path and the
   failure path are the ones that were not.
3. Probe with a throwaway service name (long, not a prefix of another probe), never the real one; remove it; a probe that hangs the Bash tool is usually
   `nssm version` (opens a dialog) - kill only that PID.
- Fix pattern: `function Nssm { $ErrorActionPreference = 'Continue'; & $nssm @args 2>&1 | Out-Null }` (the preference is function-scoped), try/catch around
  `Start-Service` that calls Rollback, and print stderr on failure.

# Other things this review settled
- "dev-server" in the task text was ambiguous: `C:\ops\watchdog\services.json` and `C:\nginx` exist on the orchestration/dev host (dev host), while the
  listings API and its IIS rule live on the test server, where there is no `C:\ops`. The repo's deploy scripts and the WP
  plugin default (`test.a client project.com/listings-api`) settle which one is meant. The dev-server watchdog only restarts local services, so it could not
  supervise a remote service anyway.
- `https://<dev-host>/<anything>` returns 200 with the Open WebUI SPA shell: a 200 there proves nothing about a path.
- Env values can be empty and still "carried over": `ANTHROPIC_API_KEY` length 0 in env.cmd and in the NSSM `AppEnvironmentExtra`; check lengths (not values)
  over SSH before believing "settings taken from env.cmd".

## Related
- [[jengo-listings-5210-review-nssm-status-throws-in-ps51-json-salary-cast-500-throwaway-pg17]] (same PS 5.1 mechanism, first-install variant)
- [[jengo-listings-5217-api-already-live-as-scheduled-task-nssm-migration-iis-not-nginx-encodedcommand-limit]] (implementer's note for this task)
- [[deploy-script-vault-fetch-between-stop-and-start-strands-service]] (another way a deploy script leaves a service stopped)
