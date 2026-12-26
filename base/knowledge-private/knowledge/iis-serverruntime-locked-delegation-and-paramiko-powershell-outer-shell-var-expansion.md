---
title: IIS serverRuntime delegation lock breaks whole site; paramiko+PowerShell outer-shell strips $vars
source: ClickUp task 869enk23q (jengo-web, PR #20) — IIS request-limit fix across 3 servers
type: pattern
date_integrated: 2026-08-22
tags: [iis, powershell, paramiko, windows-remote-ops, jengo-web]
relevance_to_jengo: two reusable remote-Windows-ops gotchas hit back-to-back during a routine IIS config task
---

# IIS `serverRuntime` delegation lock + paramiko/PowerShell outer-shell variable stripping

## Core Claims

1. **`system.webServer/serverRuntime` can be locked (`overrideModeDefault="Deny"`) at the
   `applicationHost.config` level independently per machine.** Adding `<serverRuntime
   uploadReadAheadSize="65536" />` to a single site's own `web.config` on a server where this
   section is locked does **not** just fail to apply — it breaks the **entire site** with an
   IIS `500.19` config error ("This configuration section cannot be used at this path... locking
   is either by default... or set explicitly"), for every path under that site, not just the
   feature the setting was meant to help. Confirmed live on one production server: adding the line took down every app routed through that one site until reverted.
2. **Delegation for the same section differs per machine.** The same
   `<serverRuntime uploadReadAheadSize="65536" />` line was already present and working fine on
   a *different* server — proving this
   isn't a universally-locked IIS default, it's a per-machine `applicationHost.config` policy.
   **Never assume a setting that works on one box is safe to copy to another** — test-and-verify
   (a real HTTP request through IIS, not just XML validity) after any `system.webServer` change
   that isn't `requestFiltering`/`rewrite` (the two sections virtually always delegable).
3. **When the remote Windows SSH server's default shell is already PowerShell** (not `cmd.exe`),
   sending `powershell -Command "$body = @{...}; ..."` via `paramiko.exec_command()` double-parses:
   the **outer** PowerShell shell (which is what actually executes the string paramiko sends)
   expands `$body`/`$r`/etc. in **its own scope** — where they're unset — silently reducing them
   to empty strings, **before** the inner `powershell -Command` ever runs. The failure looks like
   nonsensical parse errors (`The term '=' is not recognized`, `.token is not recognized`) with no
   indication that variable expansion, not syntax, is the actual cause. This only bites commands
   that contain `$variable` — purely static commands (`Get-Website | Select-Object ...`) work fine
   wrapped this way, which is why the bug didn't surface until a command needed `$body`/`$r`.

## Key Concepts

**Fix for #3 — always write a `.ps1` script file and execute via `-File`, never inline
`-Command "...$var..."` over paramiko.** SFTP the script up, then
`powershell -File C:\path\to\script.ps1 -Param value`. This sidesteps outer-shell expansion
entirely (there's no outer-shell string containing `$` for the remote shell to touch) and also
avoids the layered-quoting hell of nesting single/double quotes across Python → paramiko →
remote-shell → inner-PowerShell boundaries.

**Fix/mitigation for #1 — treat any non-`requestFiltering`/`rewrite` `system.webServer` addition
as untested until verified live.** Before considering a task like "add X to web.config" done:
(a) confirm the resulting file is valid XML, (b) recycle/restart, (c) **curl a real request
through the site** and confirm it's not a `500.19`. If it is, revert immediately (broken site >
missing optimization) and document that the section is locked on that box rather than trying to
force it — unlocking it means editing `%windir%\System32\inetsrv\config\applicationHost.config`
machine-wide, a much bigger blast radius than the original task.

## Implications for Jengo

- Any future task that edits `web.config` remotely via paramiko should default to the
  script-file pattern for any command touching PowerShell variables, and should always include a
  live curl-through-IIS check as part of its own verification gate — XML validity is necessary
  but not sufficient.
- `requestFiltering`/`requestLimits` (the setting this task actually needed) is virtually always
  delegable and safe; `serverRuntime` is not guaranteed to be, and the task description's own
  "indien nodig" (if needed) hedge turned out to be the right call — it wasn't needed here (no
  client certs in use) and forcing it caused a real incident.

## Connections to Existing Knowledge

- General "outer shell double-parses inner shell's variables" is a specific instance of the
  broader nested-quoting-across-process-boundaries problem this session also hit when a Python
  f-string embedded a PowerShell script inline — same root cause, same fix (externalize to a
  file).
- Complements `iis-aspnetcore-deployment-patterns.md` and
  `iis-freb-aspnetcore-provider-gap-and-safe-verification.md` (general IIS ops-safety patterns
  for this project) — this doc adds the `serverRuntime`-specific delegation trap those didn't
  cover.
