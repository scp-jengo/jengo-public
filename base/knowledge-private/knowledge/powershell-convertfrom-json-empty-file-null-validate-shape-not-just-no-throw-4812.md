# PowerShell: `Get-Content -Raw | ConvertFrom-Json` on an empty file returns $null - a try/catch fallback never fires

**Task 4812 (refinement, 2026-10-03).** Found while refining task 4806; verified in code + git history in 4812.

## Pattern
`Load-AnomalyState` (jengo-system-private/tools/consciousness/anomaly-layer.ps1) was written as
`try { return Get-Content $StateFile -Raw | ConvertFrom-Json } catch {}` followed by a default-state block.
An empty (0-byte) or whitespace-only file does NOT throw: `ConvertFrom-Json` returns `$null`, so the caller
gets `$null`, skips the fallback, and fails later on `$state.current_session`. The failure surfaces far from
the cause (a WARN in startup step 4c, not a stack trace at the load site).

Same blind spot for valid-but-wrong-shape JSON (`null`, `{}`): no throw, no fallback.

## Rule
A load-with-fallback helper must validate the SHAPE of what parsed, not just that parsing did not throw:
non-null AND every top-level property the callers dereference exists (here `baseline`, `current_session`,
`totals` - `Save-AnomalyState` dereferences `$state.totals`). Put the default state in its own helper so both
paths share it.

## Facts worth keeping
- anomaly-state.json was committed empty on 2026-06-29 (identity-private 4c7476e); last good version c50ce3f
  (342 sessions tracked, 1897 anomalies). Restore with `git checkout <sha> -- <path>` (pathspec-limited, safe in
  the shared identity repo with unrelated dirty files). The file is UTF-8 with BOM - strict parsers (Python
  `json`) need `utf-8-sig`.
- `path-resolver.ps1` honours `$env:JENGO_ROOT`, so a scratch folder with a bad `jengo-identity-private/state/*.json`
  lets you test the fallback without touching the real state file.
- `Set-Content` truncates in place; a crash mid-write can leave 0 bytes. Atomic write = temp file + `Move-Item`.
- A swallowed WARN repeats silently for months (50+ log entries): read startup-log Warnings before blaming architecture.

## Implementation result (2026-10-04, TODO pass)
Shipped as direct commits (shared repos, no PR): system-private 567267e (script) + db7d172 (AGENT_PROGRESS); identity-private 673c262 (restore from c50ce3f) + a97dee7 (first state after the fix).
- `Test-AnomalyStateShape`: state is an object, `baseline`/`current_session`/`totals` are objects, and the leaf fields Observe/Flag/Reset/Save write exist. Anything else (missing, empty, whitespace, invalid JSON, `null`, `{}`, `[]`, a string, scalar sections) falls back to the default state. `Write-Warning` (not `Write-Msg`) announces an unusable EXISTING file, so `-Silent` does not hide corruption and the output pipeline stays clean. `Save-AnomalyState` writes `<file>.<pid>.tmp` then `Move-Item -Force`.
- Verification: scratch `$env:JENGO_ROOT` harness, 12 cases x PowerShell 7 and 5.1, all pass. NEGATIVE CONTROL: the same harness against `git show HEAD:<script>` copied into a scratch tree (plus a copy of `scripts/path-resolver.ps1`) fails 9 of 12 - proof the harness can fail. Real `consciousness-startup.ps1 -Quick`: newest log entry has `Warnings: []` and "Anomaly layer online"; state advanced 342 -> 343.
- Harness pitfalls: pwsh 7 colours warnings with ANSI codes, so a `^WARNING:` filter silently stops matching; `-match` is case-insensitive, so `ERROR` matched "failed with error" inside the warning text (use `-cmatch`); piping a BOM file through PowerShell strings (`git show ... | -join`) corrupts the fixture - build fixtures from bytes; a Python heredoc that patches a `.ps1` turned `C:\temp\anomaly...` into tab/bell characters - use forward slashes.
- `consciousness-startup.ps1` sets `$ErrorActionPreference = "Stop"` and the layer inherits it; `Write-Warning` is unaffected by it, so the fallback warning does not abort startup.
- Side finding (task 4850): the `Integrate` case in the dispatch switch never returns `$result`, so with `-Silent` startup step 4c gets `$null` and skips the "Anomaly scan" log line, the `AnomalyMaxScore` metrics and the malaise check. Dead block since the layer was written.
- system-private's `origin` URL has a stale embedded token (fetch/push 401); `git fetch|push user@example.com<github-org>:<github-org>/jengo-system-private.git main` works. File line-ending trap in the same repo: [[jengo-system-private-worktree-crlf-vs-lf-blob-git-status-clean-until-first-edit-4812]].

Related: [[repo-consolidation-4806-repo-count-is-mostly-worktrees-plus-empty-json-state-file-startup-bug]]
