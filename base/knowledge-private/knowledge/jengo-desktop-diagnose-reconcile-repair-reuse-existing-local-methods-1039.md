---
title: Task 1039 refinement confirms diagnose/reconcile/repair are a "wire existing local method into existing dispatch switch" job, not new diagnostic logic - and independently reconfirms the AGI dashboard CommandResults-rendering gap
source: JengoWork task 1039 refinement (board 11, Jengo Desktop), 2026-08-31
type: pattern
date_integrated: 2026-08-31
tags: [jengo-desktop, jengo-agi, dev-identities, node-registry, heartbeat, opt-in-wiring-gap, clickup-refinement]
relevance_to_jengo: third occurrence in this cluster (after task 686's original finding and task 1040's refinement) of the same "server-command dispatch loop exists, local capability exists, the two were never connected" shape - confirms the pattern generalizes to every command type in this switch, not just scaffold/execute-task
---

## What happened

Refining task 1039 ("Process heartbeat commands (diagnose/reconcile/repair) in Desktop"), the
task's own Problem statement ("Desktop ignores the `commands` array... nothing can be
dispatched") was stale, exactly as
[[jengo-desktop-execute-task-1040-depends-on-1039-was-stale]] found for sibling task 1040 the day
before: task 686 already shipped the dispatch loop, and `NodeAgentService.DispatchCommandAsync`
(src/JengoDesktop.Host/NodeAgentService.cs, `origin/develop`) already has a real `scaffold` case
plus a shared no-op branch for `diagnose`/`reconcile`/`repair`/`update` that just logs receipt.

New finding this session (not covered by the 1040 note, which only pointed at the gap):
Desktop's own local UI already has full, real implementations of all three actions, each already
exposed as its own HTTP endpoint for local/manual use:
- `EnvironmentScanner.ScanAsync()` -> `POST /api/environment/rescan` (diagnose)
- `HealthSupervisor.ReconcileAsync()` -> `POST /api/health/reconcile` (reconcile)
- `RepairEngine.ExecuteSilentRepairsAsync()` / `PlanAsync()` / `ExecuteAsync()` -> `/api/repair/plan`,
  `/api/repair/execute` (repair; `ExecuteSilentRepairsAsync` only ever runs Silent-level items,
  which is exactly the consent boundary a server-issued repair command must also respect)

So the diagnose/reconcile/repair cases in `DispatchCommandAsync` don't need new logic written at
all - they need to call these three existing methods and wrap the result in a `CommandResultDto`,
mirroring the pattern `HandleScaffoldCommandAsync` already established (call existing service,
build result DTO, enqueue on `_pendingCommandResults` for the next heartbeat).

Independently reconfirmed via direct grep (not just citing the 1040 note): jengo-agi's
`wwwroot/index.html` Nodes dashboard already has working Diagnostic/Reconcile/Repair buttons
(`sendNodeCommand(n.id, 'diagnose'|'reconcile'|'repair')`) and the node payload sent to the
dashboard already includes `CommandResults` (`Program.cs:1565`), but zero matches for
`CommandResults` anywhere in `index.html` - the data reaches the browser and is never rendered.
Server-side command allow-list (`Program.cs:1596`) already includes all three types, so no
jengo-agi allowlist change is needed for this task, only the dashboard render.

## Why this matters

This is the third instance of the exact same shape in this one cluster (686 -> found the gap for
scaffold; 1040 -> found it again for execute-task's predecessor claim; 1039 -> found it a third
time and additionally found that the "new" work isn't new logic, just wiring). The dev-identities
node-command system was built server-first and UI-first (local manual triggers), with the
AGI-to-Desktop remote-trigger path deliberately deferred - every future "Desktop: handle command
Y" ticket in this list should be scoped down to "call the existing local method that already
backs Y's local UI button" rather than assumed to need new diagnostic/repair logic written from
scratch. Before speccing effort on any of these, check whether a same-named local HTTP endpoint
or service method already exists - if so, the task is a wiring job (small, well-bounded), not a
feature build.

## Connections

- [[jengo-desktop-execute-task-1040-depends-on-1039-was-stale]] - the immediate predecessor
  finding this one confirms and extends (task 1040, one day earlier, same cluster)
- [[jengo-desktop-node-commands-unconsumed-plus-single-arg-string-constraint]] - task 686's
  original discovery of the whole client/server wiring gap this pattern instance belongs to
- `jengo-agi-node-registry-heartbeat-command-channel-already-wired-1045` (insights.jsonl) - the
  broader "transport layer already live" finding

## Actionable takeaways

- When refining or implementing any remaining sibling in this switch (`update`, or any future
  command type), check for a same-purpose local HTTP endpoint/service method FIRST - reuse it
  rather than scoping new logic.
- The CommandResults-rendering gap on the jengo-agi dashboard is shared across every command
  type in this switch (scaffold, diagnose, reconcile, repair, update, execute-task) - fixing it
  once (as part of whichever of these tasks lands first) closes it for all the others; don't
  re-scope it into each sibling task separately.
