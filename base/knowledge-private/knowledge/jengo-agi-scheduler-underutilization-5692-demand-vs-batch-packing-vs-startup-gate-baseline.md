---
title: Jengo AGI scheduler underutilization (task 5692) - demand vs batch packing vs startup gate, plus a log-derived baseline
source: JengoWork task 5692 refinement session, 2026-10-17 (agent logs 2026-10-03..16, live board snapshot, jengo-agi source at develop 78f3da1)
type: discovery
date_integrated: 2026-10-17
tags: [jengo-agi, scheduler, concurrency, batching, startup-gate, cooldown, utilization, baseline]
relevance_to_jengo: Jengo's own throughput. "maxConcurrent=8 but 0-1 agents" cannot be diagnosed from session counts alone; this note records what is already known, what is only a proxy, and the traps in measuring it.
---

# Jengo AGI scheduler underutilization (task 5692)

## Core Claims
1. **Live setting is 8**, not the 3 in the repo's `configuration.json` (that file is a stale checkout copy; `get_status`/`get_settings` MCP show `maxConcurrent=8`, `batchProcessingEnabled=true`, `batchSharedContext=true`, `Orchestration:MaxTasksPerSession=5`).
2. **Observed utilization (proxy, 10 days to 2026-10-16):** per-minute concurrency 0 agents 73.7%, 1 agent 11.1%, 2: 5.7%, 3: 3.4%, 4: 2.6%, 5: 2.1%, 6+: 1.3%. Mean 0.63, at most 1 agent in 84.8% of minutes. This includes nights/weekends and says nothing about whether work was eligible.
3. **A live snapshot (2026-10-17 ~05:10Z) shows demand starvation:** 32 enabled JengoWork boards, 56 pollable tasks (4 backlog, 6 todo, 45 review), 46 of them in cooldown with timestamps >2 days in the future (43 are silent-exit holds), 9 human-assigned, **0 net-eligible**. The premise "despite available eligible work" is not demonstrated by this snapshot.
4. **Three code-verified scheduler gaps** (function names, jengo-agi `Services/`):
   - `OrchestrationService.CollectBatchMatesAsync` pulls up to `MaxTasksPerSession-1` (=4) same-board tasks out of the queue into ONE agent session, with no look at free slots. The session then runs them serially (`SpawnAgentAsync` loops `sessionWorks`). 5 eligible tasks on one board = 1 busy slot, 7 idle. `SelectPrimaryFromBusiestBoard` additionally weights the deepest board higher (weight multiplied by `min(count, batchCap)`).
   - `AgentCoordinator.TryAcquireSlot` uses `effectiveMax = _startupGateLifted ? _maxConcurrent : 1`, but `GetAvailableCapacity()` (the check `ProcessWorkQueueAsync` uses before spawning) ignores the gate. After every process start only 1 agent can run until the first task session ends with `!IsRateLimited` (the only place that lifts it); autonomous/SEO agents hold the slot without lifting it. The queue loop therefore "has capacity", pops tasks, runs Jev pre-flight and batch collection, and is refused with NoCapacity (task dropped, mates re-queued, 2 s delay each).
   - Silent-exit suppression (`OnTaskSilentExit`) writes a cooldown 30 days ahead, pinned to the lane's orderindex; it holds through forward moves and clears only on a regression to a lower lane. 43 of 56 pollable tasks are in this state; they are waiting on humans (merge, testing), which is a legitimate blocker class but should be reported as its own idle reason.
5. **Startup gate exposure (proxy):** 41 process starts in 14 days (one `seo_*.log` per start); time from start to first non-rate-limited session end: median 19.3 min, p90 79 min, max 710 min, 8 runs never lifted before the next restart. Confounded: a long gate period with no tasks is just idle, not lost throughput. Today's run lifted the gate only at 04:34Z (agent-99c378 timeout) after nothing ran 00:37-04:04Z.
6. **Excluded failure class is big:** of 1972 sessions, 338 were RATE_LIMITED (mean 3.4 min) and 276 AUTH_DEATH (mean 0.1 min); the 12 tasks dispatched 10+ times (309 sessions, 15.7% of sessions, only 201 agent-minutes) are all rate-limit/auth loops. 1357 SUCCESS sessions averaged 7.8 min.

## Measuring traps (cost me a wrong first result)
- Agent log **filename stamp and header `Time:` = session END, in UTC**. File mtime is local time (UTC+2 until 2026-10-25), so `mtime - filename` is exactly 2 h; using start = filename gave 99.9% "0 agents".
- Session length is `"duration_ms"` in the result JSON near the end of the log; start = end - duration_ms.
- Logs are written only on completion: timed-out sessions (e.g. agent-99c378, 30 min timeout) and in-flight ones have no log, so history under-counts long sessions. 2026-10-06 shows ~0 minutes (auth-death day) and 2026-10-11 has no logs at all.
- Per-minute max came out as 9 with maxConcurrent 8: the end-time estimate has about +-1 error (autonomous agents also hold slots).
- `task-cooldowns.json` timestamps for silent-exit entries are in the future by design; `now - Timestamp < backoff` is still the correct test.

## Implications for Jengo
- Do not "fix" low concurrency by raising `maxConcurrent`; first classify idle minutes (no eligible work / held by cooldown or silent-exit / human assignee / file conflict / startup gate / batch packing / draining / breaker).
- The right KPI is slot utilization over minutes with eligible work and closed breakers, plus throughput and time-in-queue, not mean concurrency.
- Task 5695 (more batching) and this task pull in opposite directions; the reconciling idea is slot-aware batching (batch only when eligible tasks outnumber free slots), behind a flag.

## Connections to Existing Knowledge
- Prior capacity incident: task 4188 (slot leak reconcile, `ReconcileSlots`), 5355 (refusal reasons), 4177/1791 (batching design), 3398 (board lottery), 5528 (queue instead of 503).
- `jengo-agi-self-deploy-worktree-head-zero-filled-after-bugcheck-burns-throttle-5024.md` (restart frequency context).

## Actionable Takeaways
- Baseline scripts are in `tools/5692-scheduler-baseline/` (concurrency_from_logs.py, repeat_dispatch.py, eligible_snapshot.py, startup_gate_exposure.py); run with `python -I -X utf8`, read-only.
- The implementer must reproduce with simulated sessions (no real agents on the live board) and report before/after with the same demand-conditioned definition.
