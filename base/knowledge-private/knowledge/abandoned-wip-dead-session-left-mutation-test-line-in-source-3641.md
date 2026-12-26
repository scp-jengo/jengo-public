---
title: Adopting a dead session's WIP - it can die mid-mutation-test and leave the mutation in the source
source: JengoWork task 3641 (jengo-cloud-plane, L internal cost calculation), 2026-09-21
type: pattern
date_integrated: 2026-09-21
tags: [abandoned-wip, mutation-testing, concurrent-session, liveness, orchestration]
relevance_to_jengo: an adopted worktree can look complete and still contain a deliberately broken line; liveness must be proven from processes, not only mtimes
---

# Dead session left a mutation in a source file (task 3641)

## What happened
A TODO dispatch for task 3641 found a worktree (`jengo-cloud-plane-3641`) with a draft PR, a "Started" ClickUp comment and ~1500 lines of uncommitted, complete-looking work (engine, tests, endpoints). The prior session had been doing mutation checks on its own tests: `C:/temp/jcp3641_CostEngine.bak` (pre-mutation copy), 12 `jcp3641_loop_N.txt` runs, `cut1/cut2` files. It died (or was killed when the orchestrator re-dispatched) with a mutation still applied: `BearsCostOnDay` read `false && (...)` instead of `n.CreatedUtc < dayEnd && (...)`.

`git status` and `git diff` looked perfectly ordinary. Only `diff --strip-trailing-cr <task>.bak <file>` showed the one-line difference. Tests would have failed against the mutated line; a session that trusted "the work is done" and skipped a full test run would have shipped a broken cost engine.

## Liveness check that worked (the LIVE-VS-STALE step, made concrete)
1. `find . -type f -mmin -N` over the whole worktree (excluding bin/obj/.git) repeated 3x over ~4 minutes, not just the suspect file.
2. `Get-CimInstance Win32_Process` for `claude.exe`: only ONE existed and it was the current session (CreationDate 20:14:15). The last worktree write (`CostEngine.cs`, 20:14:12) was 3 seconds BEFORE that. A prior session's `claude.exe` would still be listed if it were alive. `dotnet.exe`/`VBCSCompiler.exe` processes alone prove nothing - they are shared with other sessions and the live service.
3. File mtimes are local time (UTC+2 here); ClickUp comment epochs are UTC. Convert before comparing.

## Rules
- When a dead session's temp dir holds `*.bak`/`*_loop_*`/`*_cut*` files for the same task, it was mutation-testing: diff every `.bak` against its source file (`--strip-trailing-cr`) BEFORE trusting the diff, then run the FULL suite.
- `sed -i 's/...\r$/'` in Git Bash: the pattern silently did not match, yet the file was rewritten with LF (CRs stripped). Use the Edit tool for a one-line fix; on an untracked file with `core.autocrlf=true` the line-ending change is harmless, but it is a surprise.
- Kill only PIDs you own: `$!` from a bash background job was the MSYS wrapper PID, not `dotnet`. Use `Start-Process -PassThru` in PowerShell (exact PID) and never touch the live service process (same `CloudPlane.Api.dll` command line, started at boot).
- Verify a schema self-heal against a DB created by the OLD binary (worktree of `origin/develop`), seeded with an old-schema row - not a fresh `EnsureCreated` DB.

Related: [[live-concurrent-worktree-detection-via-repeated-diff-growth]], [[abandoned-worktree-verification-evidence-in-temp-not-committed-916]], [[agent-progress-tense-signals-abandoned-wip-completeness]].
