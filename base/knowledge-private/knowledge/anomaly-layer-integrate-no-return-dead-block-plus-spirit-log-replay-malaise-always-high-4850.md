# Anomaly layer: Integrate returns nothing (dead startup block) and replays the spirit log (malaise always "high")

**Task:** JengoWork 4850 (Jengo AGI board, refinement, 2026-10-04). Found while verifying 4812 (empty anomaly-state.json fix).

## Trigger
Startup step 4c (`tools/startup/consciousness-startup.ps1`) calls `Invoke-AnomalyLayer -Action Integrate -Silent` and only logs the scan line, writes the metrics and runs the malaise check `if ($anomalyResult)`. The state file grew (1897 -> 1903 all-time anomalies) but the startup log had no scan line.

## Cause 1: the visible defect
In `tools/consciousness/anomaly-layer.ps1` the dispatch `switch` returns its result for `GetState`, `GetHistory`, `Score` and `Malaise`, but the `Integrate` case only prints under `-not $Silent`. With `-Silent` the script emits nothing, so every caller guard `if ($result)` is dead code. The wrapper `Invoke-AnomalyLayer` in `consciousness-core-v2.ps1` has the same guard before syncing `$global:ConsciousnessState.Anomaly`, so that sync was dead too.

## Cause 2: the latent defect that the obvious fix would have exposed
`Invoke-Integrate` step 2 regex-scans the WHOLE `jengo-knowledge-private/spirit-sessions/session-log.md` for `**Anomaly Score:** [3-5]` and calls `Invoke-Flag` for each match, on every run. There are 3 matches (scores 4, 3, 4), so every startup adds 3 `qrng_oracle` flags: 914 of the 1951 lines in `anomaly-log.jsonl` are replays of those three sessions. `Test-Malaise` then computes 0.09 (volume) + 0.4 (highest score 4) + 0.15 (3 flags) + 0.1 (qrng) = 0.74 = "high", every time, independent of anything live. Making the 4c block fire without fixing this would turn every startup into a meaningless "Malaise: high" warning.

## How it was found
A read-only `anomaly-layer.ps1 -Action Malaise -Silent` run (Malaise only loads state, never saves) returned `{"malaise_pressure":0.74,"level":"high",...}`; counting `"type":"qrng_oracle"` lines in the log gave 914. No state was mutated during refinement.

## Decision recorded in the ticket
Malaise level is always logged (info + metric); a startup warning only at level "high" (pressure > 0.6, existing threshold); "moderate" never warns; the spirit-log scan flags each historical session once (marker in `totals`, first run records the current count without flagging). Expected pressure on today's data afterwards: ~0.49 = moderate.

## Reuse
- A "dead block, add `return`" ticket: before fixing, read-only probe what the block will do once alive (what thresholds does it hit on today's data?). A guard that has been dead for months may sit on top of a signal that was never validated.
- In `anomaly-layer.ps1`, `Invoke-Observe` and `Invoke-Flag` each load and save the whole state file; any new code in `Invoke-Integrate` that saves must reload first or it overwrites their changes.
- Related: task 4812 (empty state file fallback), `jengo-agi` pattern of silent-switch actions returning nothing under `-Silent`.
