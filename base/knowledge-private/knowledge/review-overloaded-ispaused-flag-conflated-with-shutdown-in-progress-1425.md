---
title: New pause-abort check reads an IsPaused flag that a real graceful shutdown also sets
source: JengoWork task 1425, PR #145 (<github-org>/jengo-agi, SelfDeployService drain-gate)
type: pattern
date_integrated: 2026-09-04
tags: [code-review, shared-boolean-flag, race-condition, graceful-shutdown, self-deploy]
relevance_to_jengo: jengo-agi is the live process that reviews and dispatches Jengo's own work — a bug that reopens its own new-agent gate mid-shutdown is a real, if narrow, self-inflicted availability risk.
---

# Overloaded IsPaused flag conflated with shutdown-in-progress (task 1425 / PR #145)

## Core Claim

When a diff adds a NEW check against an EXISTING boolean flag to implement one specific
scenario ("abort cleanly if a human pauses mid-operation"), verify every OTHER code path that
also sets that same flag — a flag can be true for more than one semantically distinct reason,
and a new check that only handles the reason named in its own task description can misfire on
every other reason too.

## What Happened

Task 1425 asked SelfDeployService's drain-wait loop (`WaitForIdleAgentsAsync`) to add: "Human
pause (IsPaused) mid-drain aborts the drain cleanly and reopens the gate." The implementer
added exactly that:

```csharp
if (_orchestration.IsPaused)
{
    _agentCoordinator.CancelShutdown();
    return false;
}
```

This is correct for its named case — an admin hitting `/api/pause`. But `OrchestrationService`
has TWO setters for `_isPaused`, not one:

- `Pause()` (via `POST /api/pause`) — the genuine "human paused for maintenance" case this
  check was written for.
- `GracefulShutdownAsync()` (via `POST /api/shutdown`) — sets `_isPaused = true` AND
  `_isShuttingDown = true` together, as the very first thing it does, then closes the agent
  gate and waits for all agents to finish before the process actually exits.

`AgentCoordinator.CancelShutdown()` already had a pre-existing doc comment from an earlier
task warning exactly against this: "Never call this from a real shutdown path... once
GracefulShutdownAsync is committed to... the gate must stay closed for the rest of that
process's life." The new pause-check violates that documented contract the moment a real
`/api/shutdown` fires while the drain-wait loop happens to be mid-poll for an unrelated
self-deploy: the very next poll iteration sees `IsPaused == true`, assumes a maintenance
pause, and reopens the gate — mid an active, committed graceful shutdown. New agents can then
spawn exactly when the process is trying to drain to zero and exit.

`OrchestrationService` already exposes a separate, more specific flag for exactly this
distinction — `IsShuttingDown` — set together with `IsPaused` in `GracefulShutdownAsync()` but
NOT set by the plain maintenance `Pause()`. The one-line fix is
`if (_orchestration.IsPaused && !_orchestration.IsShuttingDown)`.

## Why Static Reading Was Enough Here

This didn't need a live harness to confirm — the two setter sites are a few dozen lines apart
in the same file (`OrchestrationService.cs`), and the conflict is a direct, unconditional
boolean aliasing, not a timing-sensitive race whose outcome depends on scheduling. Whenever a
new check reads an existing shared flag to detect ONE specific cause, grep every OTHER
assignment site of that same flag before trusting the check is scoped correctly — a two-minute
grep (`grep -n "_isPaused = "`) surfaced this immediately.

## Generalized Rule

This is a sibling of the ORTHOGONAL/FAIL-OPEN-DEFAULT family of review checks already
documented for this project, but distinct: those catch a NEW field with a bad default value or
an unconsumed field. This one catches a NEW check reading an OLD, already-shared flag whose
true/false meaning is a union of multiple distinct real-world conditions — the new code
implicitly assumes it's a 1:1 signal for the one condition the task named. Detect by: for any
new `if (existingFlag)` branch added specifically to detect "condition X", grep every
assignment site of `existingFlag` in the codebase — if more than one distinct, semantically
different scenario sets it, the new branch is under-scoped until it also excludes (or requires)
whichever more-specific flag distinguishes the intended scenario from the others.

## Connections

- Sibling of the CAPABILITY-REMOVAL SAFETY-CLAIM NOT RE-TRACED and other "shared boolean gate"
  findings in the review checklist (see the JengoWork review-task prompt's own checklist,
  updates "42"-"68") — same root shape (a shared low-level primitive whose semantics changed or
  were never as narrow as a new caller assumes), applied here to `IsPaused` specifically.
- [[jengo-agi-on-demand-dispatch-endpoint-bypasses-poller-guards-1182]] — a different, already
  separately-tracked gap in the same gate machinery (an endpoint that bypasses the
  `_acceptingNewAgents` check entirely); not touched by this review since it's pre-existing and
  out of this task's scope, but worth linking as the same general area (self-deploy /
  agent-dispatch gate correctness) accumulating findings.
