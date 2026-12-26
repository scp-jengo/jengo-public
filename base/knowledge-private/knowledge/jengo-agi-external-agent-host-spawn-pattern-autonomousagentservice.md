---
title: AutonomousAgentService.RunSessionAsync — the reference pattern for spawning a Claude session outside ClickUp/JengoWork task dispatch
source: JengoWork task 474 (jengo-agi periodic security-scan worker), 2026-08-19
type: pattern
date_integrated: 2026-08-19
tags: [jengo-agi, agentcoordinator, scheduler, background-service, spawn-pattern]
relevance_to_jengo: jengo-agi backlog tickets increasingly ask for "a worker that spawns a real Claude analysis session on a schedule" (task 474 security scanning; likely more to come — code-quality audits, dependency-freshness checks). AgentCoordinator has TWO different process-spawn examples and only one of them is the right one to copy.
---

# AutonomousAgentService.RunSessionAsync is the pattern to mirror, not ProbeRateLimitAsync

## Core Claims

1. `AgentCoordinator.cs` contains two different `jengo.bat --orchestration` process-spawn
   examples, and they are NOT interchangeable references for a new "spawn a real analysis
   session" worker:
   - `ProbeRateLimitAsync` (line ~157) is a minimal, throwaway one-line-reply probe — no slot
     accounting, no dashboard registration, no live-log streaming, no rate-limit/instant-death
     reporting on its own result. It exists purely to answer "is the CLI still rate-limited?"
   - `AutonomousAgentService.RunSessionAsync` (`Services/AutonomousAgentService.cs` ~line 172) is
     the FULL pattern: checks `AgentCoordinator.IsRateLimited` before spawning, acquires a
     concurrency slot via `WaitForSlotAsync` (so the spawn competes fairly for the same
     max-concurrent budget as ClickUp/JengoWork task dispatch instead of silently overshooting
     it), registers with `RegisterExternalAgentAsync` so it's visible on the dashboard exactly
     like a task agent, streams output via `AppendLiveLog`, and on completion reports
     rate-limit/instant-death signals back to the shared circuit breaker
     (`ReportExternalRateLimit`/`ReportExternalInstantDeath` — both exist specifically so
     spawns outside the normal ClickUp-worker path still arm the breaker; without this,
     autonomous/scheduled spawns kept hammering into an active billing wall on every interval,
     per that method's own comments referencing a 2026-07-23 incident), then always releases the
     slot in a `finally` block.
2. `AgentCoordinator.GetJengoRoot()` is `public static` — directly reusable from any new service
   without needing to duplicate its jengoRoot-file-config-read logic.
3. `TaskIntakeService.CreateTaskAsync(request, project.ListId)` is the established way to open a
   task on a project's OWN board from an internal (non-HTTP-intake) caller —
   `VersionTrackingService.EnsureGapTaskAsync` already does exactly this. It only ever posts to
   ClickUp (`targetListId` is a ClickUp list id) — it does NOT route by
   `MonitoredProject.TaskSource`/`JengoWorkListId`, even for a project marked `"jengowork"`.
   This is a pre-existing gap in `VersionTrackingService` too, not something a new caller
   introduced; mirror the existing precedent rather than inventing JengoWork routing ad hoc.

## Implications for Jengo

Any future jengo-agi ticket shaped like "add a worker that periodically spawns a real Claude
session against a project" (not just a metadata check like version-tracking) should copy
`AutonomousAgentService.RunSessionAsync`'s slot/registration/breaker-reporting shape, not
`ProbeRateLimitAsync`'s. The probe's minimalism looks appealing (it's much shorter) but skips
concurrency accounting and breaker reporting — both real correctness requirements once a
worker's spawns are real, potentially-parallel, potentially-long-running Claude sessions
competing with task dispatch for the same finite `maxConcurrent` budget.

## Connections to Existing Knowledge

- [[jengo-agi-scheduler-worker-family-pattern-for-new-periodic-project-features]] — covers the
  BackgroundService/throttle shape (BackupSchedulerService) for the OUTER scheduling loop; this
  doc covers the INNER spawn mechanism for tickets whose per-project work is a real Claude
  session rather than a metadata check. That prior doc's Technical-notes guidance pointed at
  `AgentCoordinator`'s rate-limit-probe path as "the load-bearing mechanism" — during
  implementation of task 474 this turned out to be the thinner, wrong-fit example; corrected
  here.
- [[jengo-agi-isolated-harness-verify-without-booting-live-orchestrator]] — relevant for
  verifying a new worker like this without risking duplicate dispatch on the live orchestrator.

## Actionable Takeaways

- When refining or implementing a "spawn a real Claude session on a schedule" jengo-agi ticket,
  point the implementer at `AutonomousAgentService.RunSessionAsync`, not
  `AgentCoordinator.ProbeRateLimitAsync`.
- For an append-only "findings/state file kept inside the target repo, judged by the spawned
  agent" pattern (task 474's `.jengo/security-findings.json`): keep de-duplication and any
  create-a-task action on the C# side, keyed off a byte-for-byte comparison of the untouched
  prefix of the file (every field, not just an id) — not just trusting the agent's own judgment
  about what's already reported. A standalone throwaway console harness (jengo-agi has no test
  project) that copies the merge/dedup logic verbatim is cheap and catches real bugs before a
  live, paid Claude spawn: this exact technique caught a real bug during task 474's
  implementation — comparing only an `Id` field let a mutated-but-Id-preserved entry pass
  unnoticed, silently losing that entry's already-linked task id on the next scan.
