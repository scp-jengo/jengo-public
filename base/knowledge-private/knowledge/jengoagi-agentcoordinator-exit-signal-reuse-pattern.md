---
title: AgentCoordinator's exit-condition-signal pattern — reuse point for new "special exit" detectors
date: 2026-07-31
task: 869ec1zwr
repo: jengo-agi
---

## What

`AgentCoordinator.ExecuteClaudeCodeSessionAsync` (`Services/AgentCoordinator.cs`, ~line 355-550) already
implements the exact shape needed for detecting *any* special agent-exit condition and telling
`OrchestrationService` how to treat it, twice over:

- **Rate/spend limit:** `DetectRateLimitSignal(combinedOutput, out isSpendLimitSignal)` scans the
  combined stdout+stderr for rate-limit strings. On a hit, `AgentCoordinator` arms a circuit breaker
  (`_rateLimitedUntil`), increments `_consecutiveFailures` for exponential backoff, and fires
  `OnTaskNeedsRetry?.Invoke(work.Id)` — a delegate `OrchestrationService` wires up to clear that
  task's cooldown (see `OrchestrationService.cs` ~line 464-470) so the *next* poll retries it instead
  of waiting out a full cooldown window for a failure that wasn't the task's fault.
- **Silent exit (nothing-to-do, e.g. duplicate already-shipped task):** `IsSilentExitSignal(combinedOutput)`
  detects the inverse case and fires `OnTaskSilentExit?.Invoke(taskId, workType, status)`, which
  `OrchestrationService` uses to *extend* cooldown ~30 days instead of the normal backoff (~line
  488-510) — the opposite adjustment, same wiring shape.

## Why this matters

Task 869ec1zwr (backlog, refined 2026-07-31) asks for a third variant: an agent that exits almost
instantly with "Not logged in — please run /login" (Claude CLI auth broken) should be treated as an
**infrastructure failure** — no cooldown burned at all, not counted toward auto-block — and after K
consecutive instant deaths, dispatching should pause and the dashboard should surface an alert.

Confirmed via grep (2026-07-31) that no "not logged in" / auth-failure detection exists anywhere in
`jengo-agi` today — `ERROR_HANDLING.md`'s only auth-failure scenario is ClickUp API 401, unrelated to
Claude CLI login. This is a genuine gap, not a duplicate of existing handling.

The implementer should NOT invent new plumbing. The correct move is a third detector following the
same shape:

1. A `DetectInstantDeathSignal`-style check — likely spawn-to-exit duration (needs a timestamp captured
   at `process.Start()`, ~line 429) combined with an output-text match, since duration alone can't
   distinguish "auth broke" from any other fast crash.
2. A new delegate (or an extra parameter on the existing `OnTaskNeedsRetry`/a new
   `OnTaskInfraFailure`) that tells `OrchestrationService` to skip `RecordTaskProcessed` entirely
   (or record it with `countTowardLoop: false`, the same flag already used for the "task moved on,
   no agent spawned" drop path at OrchestrationService.cs ~968) rather than burning a normal cooldown.
3. Reuse the `_consecutiveFailures` counter shape (already exists for rate-limit backoff) for the
   "pause dispatch after K consecutive instant deaths" behavior — don't add a second counter.
4. For the dashboard alert: `CyclingResolverService`'s "Needs Attention" concept
   (`OrchestrationService.GetCyclingTasks()`) is the existing precedent for a dashboard-visible
   ops-alert surface — reuse or extend it rather than building a new alert channel from scratch.

## Connections

- [[jengoagi-headless-background-agent-kill-gap]] — a different failure mode in the same
  `ExecuteClaudeCodeSessionAsync` method (background-task timeout kill), same file, same general
  "the process can die in a way the orchestrator misreads" problem class.
- [[jengoagi-orchestrator-requeues-already-shipped-tasks]] — the broader pattern of cooldown/loop
  bookkeeping getting out of sync with what actually happened during a dispatch.
