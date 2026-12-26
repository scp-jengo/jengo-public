# Anomaly layer: Integrate must return, flag once, and warn only at "high" (task 4850)

Repo `jengo-system-private`, commit f8a4ed8. Files: `tools/consciousness/anomaly-layer.ps1`, `tools/startup/consciousness-startup.ps1` (step 4c).

## What was wrong (two stacked defects)
1. The `Integrate` case in the script's main `switch` built a result but never `return`ed it. The wrapper `Invoke-AnomalyLayer` (consciousness-core-v2.ps1) does `$result = & $layerScript ...`, so with `-Silent` it got nothing: step 4c skipped the "Anomaly scan" line, the metrics and the malaise check, and the wrapper's global-state sync (`if ($result -and ...)`) was skipped too. The task 4812 session found this and filed 4850.
2. Fixing only (1) would have exposed Integrate step 2 re-flagging the same 3 spirit-log oracle sessions on every startup (914 of 1951 log lines), keeping malaise at "high" forever.

## Pattern: once-only marker for an append-only source
- Keep a monotonic count in state (`totals.spirit_log_flagged`), not a per-item id: the spirit log only grows, so items `[marker .. N-1]` are the new ones.
- `$null` marker = first run: record N, flag nothing (do not replay history). Marker > N (source shrank): reset to N.
- Store it under `totals`, because `Reset-Session` keeps `totals` and replaces only `current_session`.
- `Observe` and `Flag` each Load + Save the whole state. A state object loaded at the top of Integrate is stale after the first of them; any marker write must `Load-AnomalyState` again right before `Save-AnomalyState`. Write the marker after each flag so a crash mid-loop does not re-flag.

## Smaller traps found on the way
- `Measure-Object -Property anomaly_score -Maximum` silently skips results that lack the property. `Invoke-Flag` returned `score` only, so a run that only flagged gave `max_score = $null`. Fixed by adding `anomaly_score` to the Flag result.
- Malaise decision (the owner's spec in the task): level always logged at INFO plus an `AnomalyMalaiseLevel` metric; WARN level and a `Warnings` entry only at "high" (pressure > 0.6). A newly appended score-5 oracle session legitimately gives "high" for that one startup, then drops back.
- "Expected today: ~0.49 moderate" was a snapshot. Observation scores come from the rolling baseline (n grows, std decays), so repeated Integrate runs move them; real data after the fix read low (0.19). Treat such estimates as "not high", not a target.

## Reusable test technique
`path-resolver.ps1` derives every directory from `$env:JENGO_ROOT`, and the wrapper also looks for `anomaly-layer.ps1` under that root. To run the real scripts against a throwaway state: create `<scratch>/jengo-identity-private/state`, `<scratch>/jengo-knowledge-private/spirit-sessions`, copy `tools` and `scripts` into `<scratch>/jengo-system-private`, set `JENGO_ROOT=<scratch>`. Without the tools copy the wrapper only prints "Script not found" and step 4c still says "online". Run on both pwsh 7 and Windows PowerShell 5.1.

## Shared-clone gotcha
`consciousness-startup.ps1` had CRLF in the working tree but LF in HEAD (`core.autocrlf=false`; check with `git ls-files --eol <file>`). The first `git diff --stat` then shows ~940 changed lines for an 11-line edit. Normalize the file to LF before committing; keep the UTF-8 BOM.

Related: AGENT_PROGRESS.md entries for tasks 4812 and 4850 in jengo-system-private.

## Review check (2026-10-04, reviewer session)
- A count-based marker assumes new items land AFTER the old ones in file order. Verify the writer: `tools/spirit/qrng-oracle.ps1` appends with `Add-Content` at EOF (below the `## Statistics` heading), so index order holds; an insert-at-top writer would flag the wrong sessions.
- A new score-3 oracle session reproduces the spec's "~0.49 moderate" exactly (3 observations 0.09 + highest 3 x 0.1 + flag 0.05 + qrng flag 0.05); score 5 gives 0.69 (high). The scan line itself still logs WARN at max score >= 3 (pre-existing), so a new oracle session shows one WARN scan line even when malaise is only moderate and `Warnings` stays empty.
- `consciousness-startup.log` is JSONL (one object per line), not a JSON array: parse the last non-empty line.
