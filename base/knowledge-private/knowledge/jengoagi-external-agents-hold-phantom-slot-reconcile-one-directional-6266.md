# jengo-agi: external agents can hold a phantom slot, and the slot reconcile only checks one direction (task 6266)

**Date:** 2026-10-22 | **Task:** JengoWork 6266 (board 1, Jengo AGI) | **Level:** 1-2 (code pattern)

## Symptom
Live meeting V14X8E (22 Oct 2026): the dashboard showed 9 running agents while `maxConcurrent` was 8 ("we already have more agents than we should be allowed").

## What was verified (jengo-agi `origin/develop`, local checkout was 24 commits behind - read with `git show origin/develop:<path>`)
- `AgentCoordinator.TryAcquireSlot()` is a compare-and-swap loop. Every `SpawnAgentAsync` caller (OrchestrationService poll loop, TransitionExecutorService, ToolAgentHost, WhatsAppOutboundRunner, Program.cs manual start / test spawn) goes through it, so a check-then-spawn race is not the cause.
- The only `ReleaseSlot()` call sites are the spawn path (once), `ReconcileSlots`, and `CompleteExternalAgentAsync`.
- `RegisterExternalAgentAsync` documents "does NOT claim a slot itself" but sets `SlotOwned = true` unconditionally. Callers that do it right: Autonomous, CyclingResolver, SecurityScan, SeoVisibility, TestRepair (all `WaitForSlotAsync` first). Callers that do NOT take a slot: `IamDeployService.cs` (~line 87) and `AgentDeployReconciler.ExecuteJobAsync` (~line 585).
- Consequence 1 (display): `DashboardBroadcaster` counts `State == Running`, so each deploy/reconcile job adds one to "running agents" with no slot behind it (8 slots + 1 deploy = 9 shown).
- Consequence 2 (real overshoot): when that job completes, `CompleteExternalAgentAsync` calls `ReleaseSlot()` for a slot it never took. The counter drops below the number of real agents, so `TryAcquireSlot` admits an extra real agent.
- `ReconcileSlots()` (task 4188) only releases when `_activeSlots > genuinelyActive`; its "impossible state" error compares `_activeSlots` to the max, never active agents to the max. The over-cap direction is therefore never flagged. `genuinelyActive` also counts the slot-less jobs, which can mask a real leak by one.

## Not verified
That a deploy/reconcile job was actually running at 19:10 UTC on 22 Oct. `configuration.json` showed `maxConcurrent: 8`, last written before the meeting, so a runtime lowering of the cap is unlikely. On recurrence, capture the status payload first: `slotsUsed` (the atomic counter) vs `activeAgents` (the Running count) and the `type` of each agent. `slotsUsed == 8` with 9 Running = slot-less agent; `slotsUsed == 9` = a real cap breach.

## Fix direction (refined in task 6266)
Default `RegisterExternalAgentAsync` to "owns no slot" with an explicit opt-in from `WaitForSlotAsync` callers; show deploy/reconcile jobs as background jobs outside the limit (a user-clicked deploy should not queue behind LLM sessions); make the reconcile count only slot-owning agents and flag both directions; add an `overCap` flag to the status payload and a regression test (parallel `TryAcquireSlot` at limit 8 -> exactly 8). The spawn-path agents do not set `SlotOwned`, so "slot-owning" must be defined as spawned agents plus external agents with `SlotOwned`.

## Reuse
- For any "count exceeds cap" report on a counter-plus-registry design, check BOTH sources: the atomic counter and the registry used for display, and every writer of the registry, not only the gate.
- A "does X, caller is responsible" doc comment next to unconditional behaviour (`SlotOwned = true`) is a sign the contract and the code have drifted.
- Handler outcome: the `created-<id>-<hex>` correlation id in a backlog dispatch prompt returned 404 from `report_handler_outcome` (no `dispatched` event existed in the task activity either); the comment + explicit status PUT fallback worked. Same family as the `run-` / `dispatch-` id 404s.
