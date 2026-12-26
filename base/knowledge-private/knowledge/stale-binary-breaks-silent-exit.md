---
title: Stale jengo-agi binary masks as agent loop — silent-exit signal not consumed
source: watchdog session 2026-04-18/19 on task 869cy8afx
type: pattern
date_integrated: 2026-04-19
tags: [jengo-agi, orchestrator, silent-exit, loop-detection, deployment]
relevance_to_jengo: A systemic false-positive watchdog trigger. Distinguishes "agents misbehaving" from "orchestrator-side deploy skew".
---

# Stale binary breaks silent-exit consumer

## Symptom
Watchdog fires on an evaluate-merge task. ProcessCount grows each poll even though every agent run emits `"Silent exit"` and the task is at the correct terminal status (`review`). Cooldown file shows a 2h stamp (from `RecordTaskProcessed` at spawn), not `UtcNow + 30d` (which `OnTaskSilentExit` would write). `loop-detection.json` still lists the task with incrementing `ProcessCount`.

## Cause
Running `JengoAGI.exe` was started from an older build. Source files (`AgentCoordinator.cs`, `OrchestrationService.cs`) have been modified since — but the running process still holds the previous DLL. `IsSilentExitSignal` / `OnTaskSilentExit` never fire in the running process, so silent-exit from agents has no effect: cooldown stays short, loop tracking never drops the entry, watchdog dispatches.

## Diagnostic
Compare timestamps:
```
ls -la <jengo-root>-agi/bin/Release/net9.0-windows/JengoAGI.dll
stat <jengo-root>-agi/Services/AgentCoordinator.cs
stat <jengo-root>-agi/Services/OrchestrationService.cs
```
If source > DLL, the process is stale.

Confirm with state files:
- `task-cooldowns.json` entry for the looping task has `Timestamp` in the near past (≤2h ahead) not ~30d ahead
- `loop-detection.json` entry still present with `ProcessCount ≥ LoopThreshold`
- Agent log stdout contains one of the silent-exit phrases (`silent exit`, `already-shipped`, `re-queue-loop protocol`)

All three together = stale binary, not an agent bug.

## Fix
1. `dotnet build -c Debug` — verify code compiles (Release build is blocked by the live EXE file lock).
2. Ask human to stop `JengoAGI.exe`, run `dotnet build -c Release`, restart. Never auto-restart the orchestrator — it disrupts in-flight agents.
3. While waiting, do NOT change task status if the task is at a legitimate terminal (e.g., `review` for already-shipped evaluate-merge). The auto-block threshold (10) will eventually fire and incorrectly move the task to `blocked`; the user must then manually restore. This is acceptable collateral damage if the rebuild happens before ProcessCount hits 10.

## Why this isn't fixable without restart
`_loopTracking` and `_taskCooldowns` live in-memory in the running process and are periodically flushed to disk via `SaveLoopTracking` / `SaveCooldownCache`. Editing the JSON files on disk gets overwritten on the next flush. Only a process restart that reloads from disk (`LoadCooldownCache` / `LoadLoopTracking` on startup) will pick up manual state edits.

## Relation to existing memories
- Complements `feedback_orchestrator_review_requeue_loop`: that memory says agents should silent-exit after ≥2 already-shipped comments. Agents ARE doing that. The new knowledge is that silent-exit depends on a binary-side consumer.
- Differentiates from `feedback_watchdog_verify_current_state`: the watchdog's "don't change status" rule still applies here — the fix is the binary, not the task state.
