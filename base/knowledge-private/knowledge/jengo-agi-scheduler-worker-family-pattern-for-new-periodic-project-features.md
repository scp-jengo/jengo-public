---
title: jengo-agi's scheduler-worker family is the reference pattern for any "add a new periodic per-project worker" ticket
source: JengoWork task 474 (backlog refinement), 2026-08-18
type: pattern
date_integrated: 2026-08-18
tags: [jengo-agi, refinement, scheduler, background-service, architecture]
relevance_to_jengo: jengo-agi is a self-hosting system - backlog tickets asking jengo-agi to gain a new periodic capability are common (this session: "run periodic security analysis on all active projects"). Grounding these in the real existing pattern instead of speccing a novel architecture keeps refined tickets buildable in one pass.
---

# jengo-agi scheduler-worker family

## Core Claims

1. jengo-agi already has an established convention for "periodically check something across all monitored projects, with a global on/off toggle": `BackupSchedulerService.cs`, `VersionTrackingSchedulerService.cs`, `DailySummarySchedulerService.cs`. Any new "add a worker that does X per project on a schedule" ticket should be refined to mirror this shape, not invent a new one.
2. The shape: a `BackgroundService` with (a) a private `Enabled` property reading a bool from `IConfiguration` (e.g. `Backup:SchedulerEnabled`, default true), (b) a fixed `CheckInterval` (e.g. hourly) the outer loop sleeps on, (c) an inner per-run method that early-returns if `!Enabled`, then filters `ProjectConfigurationService.GetConfiguration().Projects` down to projects that are both configured for the feature and "due" (a throttle field / timestamp on `MonitoredProject`, e.g. `LastPolled`), then iterates.
3. "Active project" for a periodic per-project worker = `MonitoredProject.Enabled == true` AND `LocalFolderPath` set (confirmed by reading the live `project-configuration.json`: ~20 of ~38 configured projects meet this on 2026-08-18). This is the same filter `BackupService.IsConfigured` applies for backups - reuse it rather than re-deriving "what counts as active."
4. jengo-agi already has a mechanism for spawning a one-shot Claude Code analysis session against an arbitrary target: `AgentCoordinator`'s rate-limit-probe path (`AgentCoordinator.cs:174`) spawns `cmd.exe /c jengo.bat --orchestration --model <model>` via `ProcessStartInfo` with the prompt written to stdin. This is the load-bearing mechanism for any ticket that wants jengo-agi to "run an analysis"/"review"/"audit" of a project's codebase periodically, not just check metadata - the worker doesn't need to reimplement analysis logic, it spawns an orchestration-mode session with an analysis prompt targeting the project's `LocalFolderPath`.
5. Reporting a periodic-check finding onto the affected project's own board already has a precedent: `VersionTrackingService` calls `TaskIntakeService.CreateTaskAsync` and stores the resulting task ID back onto `MonitoredProject` (`VersionGapTaskId`) so a re-run never creates a duplicate task for the same already-reported gap. Any new "report finding as a task" worker should follow the identical idempotency-field convention rather than inventing dedup logic.
6. As of 2026-08-18, jengo-agi has ZERO existing security-scanning code (`grep -ril security --include=*.cs .` only turns up comments/auth-related code, no scanner). A "periodic security analysis worker" ticket on this repo is genuinely greenfield, not a duplicate of anything.

## Implications for Jengo

Future backlog refinements on jengo-agi's own JengoWork board (board 1) that ask for "a worker that periodically does X across active projects" should, in Phase 2, go straight to reading `BackupSchedulerService.cs` as the reference shape and `ProjectConfiguration.cs` for the project model, rather than delegating a broad Explore sweep - this is a 3-file read (the target scheduler pattern, `ProjectConfiguration.cs`, and the relevant reporting precedent) that fully grounds Technical notes.

## Connections to Existing Knowledge

- [[jengowork-board1-mixes-jengoagi-meta-and-taskmanager-ui-tickets-task469]] - board 1 is a mixed inbox; this doc covers the jengo-agi-side tickets specifically.
- [[jengo-agi-isolated-harness-verify-without-booting-live-orchestrator]] - relevant if a future implementer needs to verify a new scheduler without risking duplicate dispatch on the live orchestrator.
- [[jengo-agi-external-agent-host-spawn-pattern-autonomousagentservice]] - **correction, added 2026-08-19 during task 474's implementation:** Core Claim 4 below pointed at `AgentCoordinator`'s rate-limit-probe path as the spawn mechanism to reuse. That path is a minimal one-off probe with no slot accounting, no dashboard registration, and no breaker reporting — the actually-correct pattern to mirror for a real per-project analysis spawn is `AutonomousAgentService.RunSessionAsync`. See the linked doc for the full comparison.

## Actionable Takeaways

- When refining a jengo-agi ticket asking for a new periodic per-project capability, cite the specific existing scheduler file as the pattern to mirror in Technical notes, and cite `Enabled`+`LocalFolderPath` as the ready-made "active project" filter - both save the implementing agent a full Phase-2 rediscovery pass.
- Any ticket wanting real AI-driven analysis (not just metadata checks) should be grounded in the `jengo.bat --orchestration` process-spawn mechanism already proven in `AgentCoordinator`, since jengo-agi has no separate lighter-weight analysis engine.
