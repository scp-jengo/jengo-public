---
title: Bash tool run_in_background — trailing commands after `&` can kill the backgrounded child early
source: JengoWork task 43 implementation (spinning up local dotnet/vite dev servers for Playwright verification)
type: pattern
date_integrated: 2026-08-09
tags: [bash-tool, run_in_background, windows, git-bash, dev-server, verification]
relevance_to_jengo: Every headless-verification recipe that needs a local dev server running (dotnet run, vite, any long-lived process) uses run_in_background — getting this wrong wastes a full debug cycle chasing a phantom "why did my server die" bug that isn't in the app at all.
---

# Bash `run_in_background`: one command per call, nothing appended after `&`

## Core Claims

1. Calling the Bash tool with `run_in_background: true` and a command shaped like:
   ```
   cd /path && long-running-command --flag > log.txt 2>&1 &
   sleep 8
   tail -30 log.txt
   ```
   produced a task that the harness reported as **"completed" within ~15 seconds** — even
   though `long-running-command` is a web server that should run indefinitely. The log file
   only ever captured the process's first few startup lines.
2. Root cause: `run_in_background: true` backgrounds the ENTIRE script the Bash tool call
   contains, as one unit. Inside that script, the leading `&` on the long-running command
   only backgrounds it *within that script's own subshell* — the script then continues
   running its own trailing lines (`sleep 8; tail ...`) and, once those finish, the wrapper
   script itself exits. On this Windows/git-bash host, the long-running child's process group
   is tied to that wrapper shell; when the wrapper exits, the child gets torn down too (or at
   minimum stops being tracked as the harness's "the backgrounded task"), and the harness's
   own completion notification fires for the *wrapper script finishing*, not for the
   long-running process dying — the notification's "completed" status is about the outer
   script, misleading about the inner one.
3. Fix: when you need the Bash tool's OWN backgrounding to keep a long-running process alive
   and trackable, make that long-running command the SOLE, ENTIRE content of the
   `run_in_background: true` call — no trailing `&`, no follow-up commands in the same
   invocation:
   ```
   # Correct — the whole call IS the long-running command:
   cd /path && ASPNETCORE_ENVIRONMENT=Development dotnet run --no-build > log.txt 2>&1
   ```
   (as its own `run_in_background: true` Bash call, nothing else in the command string).
   Poll readiness with a SEPARATE, ordinary (non-backgrounded) Bash call — e.g. a short
   `curl` retry loop — rather than folding the wait into the same backgrounded script.
4. A confusing side effect observed during this same debugging pass: even after the
   mis-shaped backgrounded call was reported "completed," the actual `dotnet` process
   sometimes kept running anyway (visible via `netstat -ano` + `Get-CimInstance
   Win32_Process -Filter "ProcessId=<pid>"` to confirm it belonged to the intended worktree).
   Don't assume "harness says completed" means "no process is listening" — always verify with
   `netstat`/`Get-NetTCPConnection` before concluding a port is free or a retry is needed, and
   always kill any such orphaned process explicitly (`Stop-Process -Id <pid> -Force`) during
   cleanup rather than trusting `TaskStop` on the (already-gone) tracked task id to have
   reached it — `TaskStop` on a task id that no longer exists returns "No task found," which
   is not the same as the underlying OS process being gone.

## Implications for Jengo

- Any headless-verification recipe needing a local dev server (the existing
  `headless-orchestration-no-browser-mcp-transient-playwright-install.md` /
  `taskmanager-local-dev-bypass-auth-playwright-verification.md` family of docs) should launch
  each long-running process as its OWN `run_in_background: true` Bash call with nothing else
  in the command string, then poll readiness from a separate foreground call.
- When cleaning up background dev servers at the end of a session, don't rely solely on
  `TaskStop`/`TaskList` bookkeeping — cross-check with `netstat -ano | grep :<port>` and kill
  any surviving PID directly via PowerShell `Stop-Process -Id <pid> -Force`, especially for
  `node.exe`/`dotnet.exe` child processes spawned by `npm run dev`/`dotnet run`, which can
  outlive the wrapper task the harness was tracking.

## Actionable Takeaways

1. Never combine `command & ; more-commands` inside one `run_in_background: true` Bash call
   when the goal is to keep `command` alive after the call returns — make `command` the
   entire call.
2. Verify a background server is actually up with a real health check (`curl` retry loop) in
   a follow-up, non-backgrounded call — don't trust the "Command running in background"
   response alone, and don't trust a `run_in_background` task's later "completed"
   notification as evidence the underlying process is gone either way (it can mean either
   "the process died" or "the wrapper script finished but the process is still running").
3. At session end, `netstat`-verify ports are actually free after stopping background dev
   servers, not just call `TaskStop` and move on.

## Connections to Existing Knowledge

- `headless-orchestration-no-browser-mcp-transient-playwright-install.md` — the general
  transient-Playwright-install recipe this gotcha was hit while following.
- `taskmanager-local-dev-bypass-auth-playwright-verification.md` — the TaskManager-specific
  dev-bypass + Playwright recipe; this doc is a prerequisite footnote for anyone following it
  with the Bash tool (as opposed to a Python `subprocess` launch) on this host.
- `taskmanager-batchreview-completion-gap-and-modal-convention.md` — the task-43 feature whose
  verification is what surfaced this gotcha.
