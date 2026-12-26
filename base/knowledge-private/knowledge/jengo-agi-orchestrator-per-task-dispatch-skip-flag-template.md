---
title: Per-task dispatch-skip flags in jengo-agi's orchestrator follow a repeatable 3-part template
source: JengoWork task 470 ("AI/Human next-step flag"), generalizing the pattern first shipped for ClickUpTask.IsManualTestOnly
type: pattern
date_integrated: 2026-08-18
tags: [jengo-agi, orchestration, clickupmonitor, jengoworkmonitor, orchestrationservice, dispatch, fail-open]
relevance_to_jengo: gives a copy-pasteable template for the next time a task-level flag needs to change orchestrator pickup behavior, instead of re-deriving where the two call sites live each time
---

# Per-task dispatch-skip flags follow a repeatable 3-part template

## Core Claims
1. `ClickUpTask.IsManualTestOnly` (shipped 2026-08-10, commit `e27e151`, documented in
   `manual-test-task-explicit-skip-marker.md`) was the FIRST per-task dispatch-skip flag added to
   `OrchestrationService`'s poll loop. `ClickUpTask.IsHumanNextStep` (task 470, 2026-08-18) is the
   SECOND, independently confirming the shape is a genuine, reusable template rather than a
   one-off.
2. Both flags follow the identical 3-part structure:
   - **A computed bool property on `ClickUpTask`** (`Services/ClickUpMonitor.cs`) derived from
     raw JSON fields (`Tags`/`Name` for `IsManualTestOnly`; a new `[JsonPropertyName]` field for
     `IsHumanNextStep`). Computed, not stored — there is exactly one source of truth per task.
   - **Fail-open by construction:** the property only returns `true` on an explicit, unambiguous
     match; anything else (null, missing, malformed, a real ClickUp task that never sends the
     field at all) evaluates `false` — i.e. dispatchable. This makes the flag a no-op for real
     ClickUp projects with zero extra guard code, because the underlying field is simply absent
     from their JSON.
   - **Two identical skip checks in `OrchestrationService`**, one in the ClickUp poll block, one
     in the JengoWork poll block (`PollForWorkAsync`, ~line 1017 and ~line 1123 as of task 470) —
     both loops independently build the dispatch `WorkItem` queue from their own
     `PollForNewTasksAsync()` results, so the skip must be duplicated in both, right next to the
     existing `IsManualTestOnly` check, with a matching log line
     (`⏭️ Skipping ... task '{Name}' ({Id}) - <reason>`).
3. If the flag is ALSO meant to be settable from the TaskManager UI/API (as `next_step` was), it
   additionally needs the 3-wiring-point v2-exposure fix documented in
   `jengowork-clickup-v2-value-effort-not-exposed-task468.md` on the `taskmanager` side — the two
   fixes are independent PRs in independent repos and neither blocks the other functionally
   (jengo-agi's skip fails open until the field starts arriving, so PR order doesn't matter), but
   the flag has no live effect until BOTH ship.

## Architecture / Mechanism
```
taskmanager (WorkItem.<Field>)
  → ClickUpV2Controller.TaskShape (GET + list)     ─┐  3-part v2-exposure
  → ClickUpV2Controller.V2Update*Task (PUT)        ─┘  fix (task 468 doc)
       │  JSON: snake_case field, e.g. "next_step"
       ▼
jengo-agi ClickUpTask.<Field> [JsonPropertyName]   ─┐
  → ClickUpTask.Is<X>  (computed, fail-open)        │  3-part dispatch-skip
       │                                            │  template (this doc)
       ▼                                            │
OrchestrationService.PollForWorkAsync               │
  → ClickUp block:    if (task.Is<X>) continue;     │
  → JengoWork block:  if (task.Is<X>) continue;     ─┘
```

## Implications for Jengo
- The next time a task needs "skip this task at dispatch time based on a per-task property"
  (not a status, not an assignee — those already have their own established filters), reach for
  this template directly instead of re-deriving where the two call sites are. Grep
  `IsManualTestOnly` in `Services/OrchestrationService.cs` to find both current spots; add the
  new check immediately after each, in the same style.
- No test project exists in `jengo-agi` (confirmed again on task 470) — verify a new flag's
  deserialization/fail-open logic with a standalone scratch `dotnet run` console project
  (System.Text.Json + the DTO shape only, no other dependencies needed) rather than skipping
  verification, when a live end-to-end check isn't reachable without deploying first.
- `dotnet build` alone does NOT catch a fail-open regression (e.g. accidentally flipping the
  `Equals` polarity) — the scratch-program check is cheap and catches exactly that class of bug.

## Connections to Existing Knowledge
- Origin: `manual-test-task-explicit-skip-marker.md` (the `IsManualTestOnly` addendum,
  2026-08-10) — first instance of this shape, arrived at organically rather than as a named
  template at the time.
- Sibling gap this template composes with when the flag is UI-settable:
  `jengowork-clickup-v2-value-effort-not-exposed-task468.md`.
