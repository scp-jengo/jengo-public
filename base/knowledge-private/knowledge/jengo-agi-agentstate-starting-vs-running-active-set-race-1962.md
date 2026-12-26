---
title: AgentCoordinator "active session" filters must include AgentState.Starting, not just Running
source: task 1962 (jengo-agi), PR #163 review round
type: pattern
date_integrated: 2026-09-09
tags: [jengo-agi, agentcoordinator, concurrency, race-condition, review-checklist]
relevance_to_jengo: jengo-agi is the orchestrator dispatching Jengo's own sessions — a race here means two agents can be dispatched onto the same repo/files at once, the exact failure class task 1962 exists to prevent.
---

# AgentCoordinator "active session" filters must include AgentState.Starting

## Core Claims
1. `SpawnAgentAsync` returns to the poll loop (`return agentId;`) before the fire-and-forget
   background task flips a freshly-dispatched agent from `AgentState.Starting` to
   `AgentState.Running` (Services/AgentCoordinator.cs:599, 633-642).
2. Any "which sessions are currently active" filter in `AgentCoordinator` that checks only
   `a.State == AgentState.Running` misses every agent still in `Starting` — including one
   dispatched moments earlier in the SAME poll cycle.
3. The codebase already has the correct convention: `IsTaskAlreadyRunning` (line ~1732) checks
   `(State == Starting || State == Running)`. Any NEW "active" filter added to this class should
   match that convention from the start.

## Key Concepts
- **AgentState.Starting**: the state an agent sits in between `SpawnAgentAsync` returning and its
  own background task actually launching the process and flipping to `Running`. It is a real,
  non-trivial window on a poll-loop-driven dispatcher, not a theoretical race.
- **Active-session filter**: any `_agents.Values.Where(a => a.State == ...)` expression used to
  decide "is this repo/task/file already being worked on by someone else right now."

## Architecture / Mechanism
Two call sites in `AgentCoordinator.cs` were added by task 1962's first PR pass
(`CheckFileConflict` at line 1477, `GetSessionActivitySnapshot` at line 1651) and both initially
used `AgentState.Running`-only, missing the same race `IsTaskAlreadyRunning` was already written
to avoid. Fixed in the PR #163 review round by widening both to `Starting || Running`.

## Implications for Jengo
Any future "is X currently active" check added to `AgentCoordinator` — a new dispatch gate, a new
dashboard endpoint, anything iterating `_agents.Values` for a liveness snapshot — needs the same
`Starting || Running` filter, not just `Running`. `Starting`-only misses nothing; `Running`-only
misses the dispatch-to-flip window.

## Connections to Existing Knowledge
- [[jengo-agi-file-conflict-activity-table-1962]] (if/when written) — the broader task this fix
  belongs to.
- General class: dispatch-time race windows in a poll-loop coordinator, same family as the
  fire-and-forget task-completion races documented elsewhere in this codebase's own comments.

## Actionable Takeaways
- When reviewing (or writing) any new `_agents.Values.Where(a => a.State == ...)` filter meant to
  represent "currently active" in `AgentCoordinator.cs`, default to `Starting || Running` and only
  narrow it if there's a specific reason a `Starting` agent shouldn't count.
- `IsTaskAlreadyRunning`'s convention is the canonical reference for what "active" means in this
  class — grep for it first before writing a new filter from scratch.
