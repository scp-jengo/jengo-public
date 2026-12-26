---
title: jengo-agi rate-limit probe exists but is never called automatically
source: JengoWork task 798 refinement, 2026-08-28
type: discovery
date_integrated: 2026-08-28
tags: [jengo-agi, rate-limit, orchestrator, scheduler, refinement]
relevance_to_jengo: names the exact gap between "rate-limit detection exists" and "rate-limit recovery is automatic" in Jengo's own dispatch engine
---

# jengo-agi rate-limit probe exists but is never called automatically

## Core Claims
1. `AgentCoordinator.cs` already has a full circuit breaker for Claude rate/spend limits (`IsRateLimited`, `_rateLimitedUntil`, exponential backoff 5-30min for ordinary rate limits, fixed 240min for spend/quota limits) plus a real recovery probe, `ProbeRateLimitAsync`, added ~2026-08, whose own doc comment says the fixed timer is "a guess."
2. `ProbeRateLimitAsync` has exactly one caller in the whole codebase: `POST /api/rate-limit/probe` in `Program.cs`, wired to a manual dashboard button. Nothing calls it on a timer.
3. Zero jitter/randomization exists anywhere in this codebase's schedulers — every interval (`OrchestrationService.ExecuteAsync`'s 60s dispatch loop, 10min stale-task check, 15min loop detector, 60min ClickUp folder scan) is a hardcoded fixed `TimeSpan`.
4. On 2026-08-26, this gap produced a ~19.5 hour dispatch stall (16:45 to ~12:11 the next day): the breaker kept re-arming its fixed 240-minute spend-limit backoff overnight with nobody clicking the manual probe, even though the underlying limit may have cleared hours earlier.
5. The reported "process...restarted at 12:11:09 with PID 5188" was NOT an OS-level service/process restart — PID 5188 is a spawned Claude Code CLI agent process, confirmed by matching its start timestamp in `logs/startup-*.out.txt` against the agent's own completion log. The "restart" was the in-process circuit breaker's timer finally expiring and dispatch resuming normally.

## Key Concepts
- **Circuit breaker vs. probe**: the breaker is the block (won't spawn while `IsRateLimited`); the probe is the unblock (cheap CLI call to check if the limit actually lifted). Both exist; only the probe's *automatic invocation* is missing.
- **Fixed timer as a guess**: the codebase's own comment on `ProbeRateLimitAsync` already names this design gap before task 798 did — the probe was built specifically because the fixed timer is known to overshoot.

## Key Relations
- Missing automatic caller on `ProbeRateLimitAsync` + zero jitter in the codebase → directly explains both halves of task 798's ask ("poll more regularly" and "spread the requests, don't fire on schedule").
- This is an EXTENSION of existing logic (breaker + probe both already shipped), not new logic from scratch — a future TODO-dispatch agent should wire a periodic caller onto the existing probe, not build new rate-limit detection.

## Architecture / Mechanism
See `Services/AgentCoordinator.cs` lines ~67-257 for breaker+probe; `Services/OrchestrationService.cs` `ExecuteAsync` (~line 592+) for the existing fixed-interval `BackgroundService` polling pattern to copy for the new periodic caller; `Program.cs:781-787` for the current manual-only wiring.

## Implications for Jengo
- When refining or implementing rate-limit-recovery work on jengo-agi, always check whether `ProbeRateLimitAsync` (or its successor) already exists before assuming detection logic needs to be built — the actual gap is almost always "not wired to run automatically," not "doesn't exist."
- A PID appearing in a bug report about jengo-agi is very likely a *spawned agent* PID, not the host process — don't assume a service crash/restart without checking `logs/startup-*.out.txt` against the PID first.

## Connections to Existing Knowledge
- [[jengo-agi-scheduler-worker-family-pattern-for-new-periodic-project-features]] — the existing `BackgroundService` pattern (`BackupSchedulerService.cs`, `VersionTrackingSchedulerService.cs`, `DailySummarySchedulerService.cs`) this fix should follow.
- Distinct from `reflection-log-status-claim-vs-live-clickup-rate-limit-gap.md`, which covers ClickUp's own short-lived (15-25s) API rate limiting — a different, unrelated limit from the Claude/Anthropic spend-limit breaker this doc covers.

## Actionable Takeaways
- Task 798 was refined (not implemented) with a Done-when spec: wire a periodic `BackgroundService` that calls the existing probe while rate-limited, with a randomized interval, and resumes dispatch immediately on a positive probe result.
- No config value for polling intervals exists in this codebase at all today — any implementation needs new hardcoded-with-jitter code, not a config tweak.
