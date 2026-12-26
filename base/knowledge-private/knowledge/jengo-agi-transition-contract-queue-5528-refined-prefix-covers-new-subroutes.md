# Transition-contract dispatch: queue instead of 503 (task 5528, refined 2026-10-14)

JengoWork board 1 (Jengo AGI), refined to `refined`, intent_confidence 80, effort 3 -> 8, risk 35. No code written; the spec is in the task description.

## Core Claims

- **The failing path.** `POST /api/transition-contracts/execute` (Program.cs) -> `TransitionExecutorService.DispatchAsync` -> `AgentCoordinator.SpawnAgentAsync`. A null return becomes `DispatchRefusedResponse` = HTTP 503. On 13/14-10 a burst of ~17 lane entries was refused at the slot cap; TaskManager fires once and does not retry.
- **Which refusals are transient.** `SpawnAgentAsync` records a `DispatchRefusal` code at the gate that refused (see [[jengo-agi-5355-dispatch-refusal-reason-recorded-at-gate-keyed-by-work-id-pr268]]). `no_capacity`, `draining` (self-deploy), `rate_limited` and `file_conflict` clear on their own, so they are queueable. `already_running` is a duplicate, `provider_*`/`identity_*` need a human on the Providers page, `auth_broken` needs a human `/login` (it only half-opens with a probe). Queueing everything would park work behind a human-gated condition with no signal.
- **Soft start after a restart.** `TryAcquireSlot` uses `effectiveMax = _startupGateLifted ? _maxConcurrent : 1`, so right after a restart only one slot exists. A queue that drains after a self-deploy must treat that as slow, not as failure. `SetMaxConcurrent` is clamped 1..10.
- **Persistence precedent.** Runtime state files (`task-cooldowns.json`, `session-activity.db`, `loop-detection.json`) live in `C:\deployed\jengo-agi` and are older than the last deploy's binaries, so they survive a self-deploy. A flat JSON queue file in `AppContext.BaseDirectory` follows the same convention. Do not confuse with `ServiceFolderDeploy` (robocopy /MIR + `PreservedFiles`): that class serves the IAM deploy, not jengo-agi's own.
- **Design trap: an allow-list that matches by prefix also covers every future sub-route.** A new route (for example a queue status GET) under an allow-listed prefix inherits no authentication unless its handler checks it itself, so the status route should return only counts, task ids, positions and ages, never instruction text or task descriptions.
- **Caller contract.** TaskManager `TransitionEventService` only checks `IsSuccessStatusCode` and logs a snippet of the body; its HttpClient times out at 10 s. A `202 {status:"queued"}` is therefore safe, and enqueueing must return immediately (never block waiting for a slot). The retry task on board 3 (5524) stays useful for network errors only.
- **Verification without a live orchestrator.** jengo-agi has no way to run a second copy safely (duplicate dispatch), so the spec asks for a fake dispatcher + capacity probe injected into the queue for the 20-contract/cap-3 burst test, plus an HTTP test with a real coordinator whose slots are filled via `TryAcquireSlot()` (the refusal happens before any process is spawned). See [[jengo-agi-isolated-harness-verify-without-booting-live-orchestrator]].

## Refinement mechanics seen on this task

- The task arrived in `backlog` with value/effort/urgency/intent_confidence already filled by the filing session, and effort was understated (3 for a persisted queue + drain service + endpoint + tests). Re-estimate effort from the code read, keep value/urgency unless evidence contradicts them.
- A PUT with `name`+`description`+`effort`+`risk`+`intent_confidence` did NOT move the task out of `backlog`; the explicit `status=refined` PUT was required and landed with no gate error. Same as [[jengowork-refined-auto-advance-blocked-by-extra-score-field-3054]].
- The 2485-character description cap needed four trim passes for a spec with five Done-when items. Cut sentences of the Problem/How-to-test first; keep Done-when and the security note.
- `skills/clickup-refinement.md` is about 720 KB: a plain `Read` fails twice before offset/limit works. Use `Grep '^#{1,3} '` for the outline, then read lines 12-60 (credentials + Phase 1), 161-190 (comment-preserve + detail placement), 244-320 (Phase 4-5).

## Open uncertainties for the implementer

- The poller's own work queue (`OrchestrationService._workQueue`) and a transition queue compete for the same freed slots; a fake-dispatcher burst test does not prove fairness between them.
- The 24 h expiry, the 500-entry cap and oldest-first (not priority) were added by the refinement, not asked for in the ticket.
- Lane check compares the live status NAME (`JengoWorkMonitor.GetTaskLiveInfoAsync`) with `ToLaneName`; the contract also carries `ToLaneId`, but the live-info call does not return it.
