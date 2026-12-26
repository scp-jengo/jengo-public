---
title: jengo-components extraction cluster - methods sharing the same portable dict can still be non-portable individually (mode 13)
date: 2026-08-26
category: clickup-refinement
status: active
---

## Context

Refining task 678 ("jengo-components: Extract OrchestrationService to dotnet/agents"), a
sibling in [[jengo-components-extraction-cluster-hard-predecessor-676]]. Source:
`<jengo-root>-agi\Services\OrchestrationService.cs` (task's stated `E:\` path is the usual
stale drive letter) - 1770 lines, a `BackgroundService` that polls ClickUp/JengoWork/GitHub and
dispatches agents. COMPONENTS.md's `dotnet/agents` row already named it correctly: "Loop
detection, cooldown with exponential backoff (30m-8h), persisted across restarts."

## The gap

Mode 7 (task 677, AgentCoordinator) established: map keyword/dependency hits against method
boundaries before concluding a god-class has no separable core. Applying that lesson here at
first suggested a wider boundary than is actually safe: `IsTaskInCooldown`,
`RecordTaskProcessed`, `PruneCooldownCache`, `Load/SaveCooldownCache`, `Load/SaveLoopTracking`,
`GetLoopTracking`, `GetCyclingTasks` are all genuinely pure (string-keyed dicts, `ILogger<T>`,
file I/O only) - a clean extractable core matching COMPONENTS.md's description exactly.

But three more methods read and write the SAME `_loopTracking`/`_taskCooldowns` dictionaries -
`ReconcileLoopTrackingAsync`, `CheckForLoopingTasksAsync`, `AutoBlockTaskAsync` - and are NOT
portable: they call `_clickUpMonitor`/`_jengoWorkMonitor` directly (`GetTaskLiveInfoAsync`,
`GetSelfUserIdAsync`) to check a task's live status/assignees before deciding whether to keep or
drop a tracking entry, and `AutoBlockTaskAsync` posts back to ClickUp/JengoWork. Sharing state
with the portable core is not the same test as being portable - each method needs its own
dependency check independent of which fields/dicts it touches.

## The pattern to reuse

When scoping a "reusable core" inside a larger service for a `jengo-components`-style
extraction: don't stop at "does this method touch the same private fields as the core" -
check each candidate method's OWN body for calls into project-specific services, even when it
sits right next to (and mutates the same dict as) methods already confirmed clean. A god-class's
non-portable surface can interleave with its portable surface at the level of individual
methods sharing state, not just at the level of clearly separate class regions (mode 7's
"82% of the file in five prompt-builder methods" was a cleaner, more spatially separated case
than this one).

## Resolution

Refined straight to `refined` (repo already exists, no predecessor, no the owner judgment call -
same precedent as every prior sibling in this cluster). Done-when explicitly lists the exact
methods to copy AND explicitly excludes the three same-dict-but-coupled methods by name, plus
requires genericizing the two hardcoded state-file paths into constructor parameters.

## Connections

- [[jengo-components-extraction-cluster-hard-predecessor-676]] - cluster hub; add this as the
  thirteenth documented mode.
- [[jengo-components-extraction-god-class-partial-core-677]] - mode 7, the "map hits against
  method boundaries" lesson this task refines further: boundary-mapping must be per-method
  dependency inspection, not just "which region of the file."

## UPDATE 2026-09-29 (implementing task 678 — mode 13 goes one level deeper: a single branch
inside an already-confirmed-portable method can itself be non-portable)

Landed as PR #46 (`<github-org>/jengo-components`, `dotnet/agents/CooldownLoopTracker.cs`). The
refinement's own Done-when list named `IsTaskInCooldown` as one of the methods to copy
verbatim — but implementing it found a dependency this doc's mode-13 analysis didn't catch:
`IsTaskInCooldown`'s `OrderIndex`-based "silent-exit lane suppression" branch calls
`WarmStatusLadder(listId, source)`, which does `await _jengoWorkMonitor.GetListStatusLadderAsync(listId)`
— a genuine, real network call into a JengoWork-specific monitor, sitting inside a method the
task's own Done-when explicitly lists as portable.

**Why mode 13's own check didn't catch it:** mode 13 says "check each candidate method's OWN
body for calls into project-specific services" — that check is usually applied at the level of
"does this whole method call `_clickUpMonitor`/`_jengoWorkMonitor` anywhere in its top-level
body." `IsTaskInCooldown`'s own top-level body doesn't call a monitor directly — it calls
`WarmStatusLadder`, a private helper *within the same class*, which is the one that reaches the
monitor. A method-body scan for monitor calls misses a dependency one indirection away through
a same-class helper, unless the scan also recursively checks every private method the candidate
calls.

**Confirming evidence the branch was genuinely safe to drop, not just inconvenient:**
`OrderIndex` (the field `ResolveOrderIndex`/`WarmStatusLadder` exist to serve) is only ever SET
by the already-excluded silent-exit-handling code path — `RecordTaskProcessed` (also explicitly
listed as portable) never sets it, always constructing `CooldownEntry` with the 3-arg
constructor that defaults `OrderIndex` to null. So in a correctly-scoped extraction using only
the portable methods, the branch is unreachable dead code, not a missing feature — dropping it
(and the `listId`/`source` parameters that existed only to feed it) is a no-op for any consumer
of the extracted API, not a functional regression.

**Sharpened rule for the rest of this cluster (and any future god-class extraction):**
"does this method call a project-specific service" is not answerable from the method's own
top-level statements alone — trace every private helper it calls, transitively, before
concluding a Done-when-listed method is genuinely dependency-free. A method can be 100% correct
to include AND still smuggle in a real dependency through one of its own private call targets.
