---
title: TaskManager 4680 - quote validity finished in PR #411 by adopting a dead session's committed-but-unpushed branch; and Start-Process -ArgumentList with a `;` in a quoted logger arg silently runs the wrong command
source: JengoWork task 4680 TODO dispatch (TaskManager board 3), PR <github-org>/taskmanager#411, 2026-10-15
type: discovery
date_integrated: 2026-10-15
tags: [taskmanager, adopted-wip, unpushed-commits, develop-red, dotnet-test, trx, powershell, start-process]
relevance_to_jengo: any session that fans out long test runs from PowerShell, and any TODO dispatch that finds a task-named worktree that looks finished
---

# 4680 quote validity: what the situation was

- PR #368 (task 4682) merged the 4680 backend (basis stored, stale on change, reuse, planning gate) but left the task-panel quote line,
  the MCP `confirm_quote` tool, the `quote` endpoints and the design doc UNCOMMITTED in the 4682 worktree. That is why 4680 kept
  looking "done" in git while its own acceptance criteria were not met (the endpoints did not exist on develop; ~17 tests 404'd).
- The 4365 commercial-quote approval (PR #387) set `QuotedCost` without recording the 4680 basis, so a price the client had just
  approved read `stale`/`unrecorded` and `has_quoted_cost` could refuse it. Fixed in #411 by recording the basis on approval
  (`QuoteValidity.Record(item, commercialQuoteVersion: v)`), the commercial version kept as provenance only (not part of the inputs hash).
- A prior session (run-61a3dcbf924d) did all the work, merged develop, then died: worktree clean, `git status -sb` said
  `ahead 5` of its own remote branch, draft PR body still "WIP - plan", AGENT_PROGRESS entry "Verified: not yet". Nothing was lost
  because it was all COMMITTED; it only had to be verified, pushed and published. The tell is `ahead N` on a clean tree, not a dirty tree.

# How "0 new failures" was proven (develop has ~100 red tests, task 5588)

Ran the full backend suite on the branch AND on a clean `origin/develop` worktree, diffed the failing test NAMES from the two `.trx`
files (see the 5615 note for the method). Result: branch 52 failed, develop 102 failed, 0 failing only on the branch. The 50 that turn green
were not luck: `VerifyGateService` dropped the policy row `Notes` from the "transition is forbidden" message on the move paths that use
one overload (tests assert the reason text), and the `quote` endpoints were missing. Always categorise the "fixed on branch" set by
failure message so the PR body can say WHY they pass, instead of claiming a vague "also fixes 50 tests".

# Trap: Start-Process -ArgumentList drops the quotes, `;` then splits the command

```powershell
Start-Process pwsh -ArgumentList '-NoProfile','-Command','cd X; dotnet test P --logger "trx;LogFileName=C:\temp\a.trx" > C:\temp\a.log 2>&1'
```
PowerShell 7 joins `-ArgumentList` items with spaces WITHOUT re-quoting. The inner `"` are consumed, so the child sees
`--logger trx;LogFileName=...`: `dotnet test` runs with plain `--logger trx` (default file name in `TestResults/`), and
`LogFileName=...> a.log` becomes a separate statement. Symptom: both runs worked, but `C:\temp\a.log` and `a.trx` never appeared.
Nothing errors. Fix: use `--logger "trx;LogFileName=..."` via a script file, or accept the default `TestResults\*.trx` and glob it
(that is what worked here), or use `Start-Process -RedirectStandardOutput` and single-quote-wrap the whole logger argument.

Related: [[taskmanager-5615-sprintlist-red-conflict-merge-older-side-plus-build-fix-semantic-change-verify-by-trx-name-diff]],
[[feedback-reused-worktree-dotnet-test-rebuild-no-incremental-first]] (rebuild `--no-incremental` before judging tests).
Two full-suite runs plus vitest at once starved vitest ("Timeout waiting for worker to respond"); run the frontend suite when the
dotnet runs are finished.
