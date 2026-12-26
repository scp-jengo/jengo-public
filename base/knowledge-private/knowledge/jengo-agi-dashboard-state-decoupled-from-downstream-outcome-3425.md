---
title: jengo-agi dashboard History status is process-exit-code-only, decoupled from real task outcome
source: JengoWork task 3425 refinement (backlog dispatch), 2026-09-14
type: discovery
date_integrated: 2026-09-14
tags: [jengo-agi, dashboard, agentcoordinator, orchestrationservice, dispatch-verification]
relevance_to_jengo: jengo-agi is Jengo's own dispatch/monitoring surface — a wrong status label here misleads both the owner and future agent sessions about whether dispatched work actually succeeded.
---

# jengo-agi dashboard History status is process-exit-code-only, decoupled from real task outcome

## Core Claims
1. The jengo-agi homepage's History table (`wwwroot/index.html:352-376`) only ever shows `Running`/`Starting`/`Completed`/`Failed`/`Cancelled` — there is no `Success` state anywhere in the pipeline.
2. `Completed` vs `Failed` is decided purely by the dispatched CLI subprocess's own exit code (`AgentCoordinator.cs:1372`, `return exitCode == 0`), plus a few false-failure detectors (timeout, rate-limit signal, auth-death signal). It never consults the task's real downstream status (JengoWork status transition, PR merge).
3. In a batch session, `agent.State = allSucceeded ? Completed : Failed` ANDs across every task in the batch (`AgentCoordinator.cs:~881,922`) — one failing sibling task marks every row in that batch `Failed`, even a task that individually succeeded.
4. The code that DOES know the real outcome already exists — `OrchestrationService.OnWorkFinished` (`:684-694`) calls `EnforcePostSessionStatusRulesAsync` (`:1081-1120`), which calls `JengoWorkMonitor.GetTaskStatusAsync` (`:1083`) — but this runs AFTER `agent.State` is already set and broadcast, and it never writes the verdict back into `agent.State` or triggers a re-broadcast.

## Key Concepts
- **AgentState enum** (`AgentCoordinator.cs:~8859-8868`): `Starting, Running, Completed, Failed, Cancelled`.
- **Process-level outcome** vs **task-level outcome**: two genuinely different signals that this codebase conflates into one field.

## Architecture / Mechanism
`ExecuteClaudeCodeSessionAsync` spawns the CLI, watches stdout for known failure signals, and returns a bool purely about the process. That bool sets `agent.State` and immediately broadcasts via SignalR/`/api/agents`. Only afterward does `OrchestrationService` check the real JengoWork/PR outcome — completely decoupled from the dashboard label.

## Implications for Jengo
- Any dispatched-agent session that reads its own dashboard History row to sanity-check a prior run's outcome cannot trust `Completed`/`Failed` as evidence of real task success — it must query JengoWork/PR state directly instead.
- This is the likely root cause of task 3425's bug report: a task that moved review→testing and merged its PR still showed `Failed`/`Completed`, never `Success`.

## Connections to Existing Knowledge
- Complements `jengoagi-orchestrator-requeues-already-shipped-tasks` family of notes (orchestrator-side re-dispatch confusion) — this is the dashboard-display half of the same underlying "process outcome != task outcome" gap.

## Actionable Takeaways
- Task 3425 (refined, value=8, effort=8) specs the fix: add a genuine `Success` state fed by `EnforcePostSessionStatusRulesAsync`'s existing downstream check, with re-broadcast wiring so the dashboard updates after the fact.
- Any FUTURE agent auditing jengo-agi's own reliability should treat `AgentState.Completed` as "process exited 0", not as "the work was good."

## Update 2026-09-14 — shipped via sibling task 3433, PR #201

Fixed. A brand-new task (3433) was filed independently from a live meeting demo of the exact
same bug, with no cross-reference to this already-refined 3425 — the TODO dispatch on 3433
found this note's own diagnosis, implemented the fix here, and cross-referenced 3425 back
(comment + same `review` status + same `implementation_confidence`) so it does not get
separately re-implemented. This is the general "two tickets, one root cause, one never
progressed past refined" pattern — worth checking JengoWork board 1 for a sibling task by
topic keywords (not ID) whenever a `refined`-but-unimplemented task's exact symptom shows up
again in a fresh bug report.

Implementation: `AgentState.Success` (`AgentCoordinator.cs`), computed via a new pure predicate
`OrchestrationService.IsConfirmedGoodOutcome(status, evidenceConfirmed)` — `true` for
`done`/`archive` (reaching these at all is itself real completion evidence, regardless of how
the score-gate revert-to-testing mechanics resolved) and for `review`/`testing` only when the
[F2.4] evidence gate did not have to revert for genuinely missing evidence. Extracted as a pure
`internal static` function specifically so it's unit-testable without a mocked HttpClient —
following the same precedent `IsCommentGateRequired`/`ResolveCommentGateAnchorMs` already set
in this file (see `OrchestrationServiceCommentGateTests.cs`'s own doc comment: "this project has
no mocked HttpClient to drive the full async gate chain end-to-end"). `AgentCoordinator`
re-broadcasts a `"success"` `AgentEvent` for the primary task specifically because the real
downstream check only resolves in the outer `finally` block, AFTER the exit-code verdict was
already broadcast — a genuinely successful task must not be left showing the earlier, wrong
`Failed`/`Completed`.
