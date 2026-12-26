---
title: jengo-agi AgentCoordinator already tracks per-agent PIDs but exposes no manual cancel
source: JengoWork task 545 refinement ("I want to be able to cancel a running task")
type: discovery
date_integrated: 2026-08-19
tags: [jengo-agi, AgentCoordinator, process-management, taskmanager, refinement]
relevance_to_jengo: jengo-agi is the very orchestrator dispatching Jengo's own autonomous sessions — this documents exactly what infrastructure already exists for controlling those live processes, so future tasks in this area don't have to re-derive it via Explore.
---

# jengo-agi AgentCoordinator has PID tracking, no manual cancel

## Core Claims
1. `Services/AgentCoordinator.cs` already tracks every in-flight dispatched agent in a `ConcurrentDictionary<string, AgentInstance> _agents` keyed by `AgentId`.
2. `AgentInstance` already carries `ProcessId` (captured at dispatch, ~line 639), `CurrentWork` (the task id), and `State` (`Starting`/`Running`/`Completed`/`Failed`) — everything needed to target and kill one specific agent's OS process already exists as data.
3. The only existing process-lifecycle control is a hardcoded timeout (`CancellationTokenSource`, 30 min for a real session ~line 693, 5 min for the rate-limit probe ~line 202), which on expiry calls `process.Kill(entireProcessTree: true)` (~lines 210, 702).
4. There is no manual, per-agent cancel path anywhere. The existing clear action only prunes already-*completed* dashboard entries, never touches a live process. The existing force-kill action exits the entire orchestrator **host**, taking down every concurrently running agent, not just one.
5. The status page already polls the agent list and filters on running/starting agents for a live dashboard — a natural place to surface a future cancel button.
6. `TaskManager` (`<github-org>/taskmanager`) has NO concept of a "running" task at all — only static workflow lane kinds (`LaneKinds.cs`: intake/refinement/ready/inprogress/review/testing/done/closed). The `busy` swimlane some boards use is just a name a task can sit in; nothing moves a task there based on a live process actually being alive. "Cancel a running task" is a 100% jengo-agi-side feature, not a TaskManager feature.

## Key Concepts
- **Live agent record** = `AgentInstance` in `AgentCoordinator._agents`, the single source of truth for "is a task currently being worked and by which OS process."
- **Host-kill vs. agent-kill** = force-kill (whole orchestrator process) is categorically different from a hypothetical per-agent cancel; conflating them is the main implementation risk for any future ticket in this area.

## Architecture / Mechanism
Dispatch → `Process.Start`/`ProcessStartInfo` (two call sites: line ~174 rate-limit probe, line ~639 real session) → registered into `_agents` with its PID → either finishes normally, or the 30-min `CancellationTokenSource` fires and kills the tree. No code path today lets a human or the dashboard trigger that kill early for a single agent while leaving siblings running.

## Implications for Jengo
Any future ticket about stopping/pausing/monitoring a specific in-flight agent dispatch should start from `AgentCoordinator.cs`'s existing `_agents` dictionary and the existing timeout-kill call as the reusable primitive, rather than re-investigating whether tracking exists. Do not reuse the force-kill action for anything agent-scoped — it is host-scoped by design.

## Connections to Existing Knowledge
- `jengowork-board1-mixes-jengoagi-meta-and-taskmanager-ui-tickets-task469.md` — board 1 is a mixed jengo-agi/taskmanager inbox; this ticket resolved cleanly to jengo-agi-only, no TaskManager change needed.

## Actionable Takeaways
- A future "add cancel" implementation task can skip re-discovery: reuse `AgentInstance.ProcessId` + the existing `process.Kill(entireProcessTree: true)` call, add a `CancelAgent(agentId)` method plus a per-agent cancel route next to the existing agent routes (authenticated), and surface a button in the status page.
