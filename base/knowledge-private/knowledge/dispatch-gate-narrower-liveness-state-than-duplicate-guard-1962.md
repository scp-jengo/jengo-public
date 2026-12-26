---
title: A new dispatch-time gate can check a narrower "is this session live" state than an established sibling guard in the same class
source: JengoWork task 1962, PR #163 (<github-org>/jengo-agi), review session 2026-09-07
type: pattern
date_integrated: 2026-09-07
tags: [code-review, race-condition, agent-coordinator, dispatch-gate, jengo-agi]
relevance_to_jengo: jengo-agi is Jengo's own dispatch engine; this exact class recurs anywhere a new gate reads live in-memory state that a fire-and-forget background task also mutates
---

# Dispatch-gate liveness-state race: new gate narrower than an existing sibling guard

## Core Claims

1. When a class already has an established "is this session/record still live" predicate used by one guard (e.g. duplicate-dispatch prevention), a NEW guard added later in the same class can reinvent that predicate more narrowly — and the narrower version reintroduces exactly the race the original predicate was built to close.
2. `SpawnAgentAsync` in `Services/AgentCoordinator.cs` creates the agent in `AgentState.Starting` and only flips it to `AgentState.Running` inside a fire-and-forget `_ = Task.Run(async () => { agent.State = AgentState.Running; ... })` — a background continuation that has not necessarily run by the time `SpawnAgentAsync` itself returns (`return agentId;` follows immediately, with no `await` in between).
3. The pre-existing `IsTaskAlreadyRunning` guard (checked at the top of `SpawnAgentAsync`) already knows this and checks `(a.State == AgentState.Starting || a.State == AgentState.Running)` — both states count as "live" for its purpose.
4. PR #163's new dispatch-time file-conflict gate (`CheckFileConflict` → `_agents.Values.Where(a => a.State == AgentState.Running)`) checks ONLY `Running`, missing `Starting`. Since the orchestration poll loop (`OrchestrationService`) calls `SpawnAgentAsync` sequentially for multiple queued work items in one cycle, a second same-repo dispatch issued while the first session is still in `Starting` will not see the first session as active at all — the exact "two agents dispatched at once against the same repo" scenario the ticket exists to prevent.
5. The same narrower `AgentState.Running`-only filter also appears in the new `GetSessionActivitySnapshot` (dashboard "active" flag) — lower severity, display-only, but the same drift.

## Key Concepts

- **Liveness predicate drift**: a class can define "is this record still active" in more than one place if a new feature reinvents the check instead of reusing/matching an existing one. Any state transition that happens asynchronously (a background `Task.Run`, an event handler, a poller) creates a window where the state a naive filter checks for hasn't been reached yet, even though the record already exists and should already count.
- **Fire-and-forget state transition**: `_ = Task.Run(...)` intentionally lets the outer method return before the inner lambda's first line executes. Any code relying on the lambda's early side effects (like a state flag) having already happened by the time the outer method returns is making an unfounded assumption about TPL scheduling order.

## Architecture / Mechanism

`SpawnAgentAsync` flow: early gates (duplicate task, rate limit, auth-broken) → [NEW: file-conflict gate] → slot claim → `agent = new AgentInstance { State = Starting }` → `_agents[agentId] = agent` → `_sessionActivity.RecordDispatch(...)` (so a SQLite row exists immediately, at `Starting`) → several `await`s (broadcast, self-assign) → `_ = Task.Run(async () => { agent.State = Running; ... })` → `return agentId;`.

The orchestration loop (`OrchestrationService`, `foreach` over queued work items) calls `await _agentCoordinator.SpawnAgentAsync(work, batchMates)` per item, synchronously, with no artificial delay between items. Because `SpawnAgentAsync` returns well before the fire-and-forget task necessarily starts, back-to-back dispatches in the same poll cycle can race: item B's `CheckFileConflict` call may run while item A's agent is still `Starting`.

## Implications for Jengo

- Any future dispatch-time gate added to `AgentCoordinator` (or an analogous coordinator elsewhere) must reuse the class's own already-worked-out liveness predicate rather than writing a fresh one. Grep for `AgentState.Running` filters in the target file and cross-check them against `AgentState.Starting || AgentState.Running` sites before trusting a new one is complete.
- This is a general review heuristic, not jengo-agi-specific: whenever a new gate/guard reads a "live"/"active" set of records that another established guard in the SAME class already reads, diff the two filters. A narrower filter in the new code is a strong, cheap-to-spot signal of exactly this race class — no live repro needed, the asynchronous state-transition code path makes the window real and un-timing-dependent to reason about (not merely theoretically possible).

## Connections to Existing Knowledge

- Sibling of the extensive "ADJACENT-FIX-REGRESSION CHECK" and "STALE-HOOK-SUPPRESSION-REFERENCE" review patterns already documented for other repos (a client-platform) — same shape: new code sits right next to an established, hard-won pattern in the same file and diverges from it without noticing.
- Distinct from `jengo-agi-viaproxyitemkey-anti-pattern-recurs-audit-whole-file-1742.md` (a different jengo-agi recurring-pattern-divergence finding) but same genre: "audit the whole file's established convention before trusting a new addition follows it."

## Actionable Takeaways

- Fix applied via review verdict (CHANGES REQUESTED, not applied directly by the reviewer): widen `CheckFileConflict`'s and `GetSessionActivitySnapshot`'s `AgentState.Running`-only filters to `(State == Starting || State == Running)`, matching `IsTaskAlreadyRunning`'s existing convention.
- When reviewing any PR that adds a dispatch/session/record "is this active" check to a class that already has one, always diff the two predicates before approving — do not assume consistency from proximity or shared naming.
