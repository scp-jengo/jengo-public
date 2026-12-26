---
title: Batched multi-task agent runs (task 5695) - slot batching already exists but shares no context, so the ticket is benchmark-first
source: JengoWork task 5695 (board 1, jengo-agi, BACKLOG refinement), 2026-10-17
type: pattern
date_integrated: 2026-10-17
tags: [jengo-agi, batching, token-efficiency, benchmark, pipeline-lanes, refinement, dispatch]
relevance_to_jengo: before building anything that "processes several tasks in one agent session", read OrchestrationService.CollectBatchMatesAsync and AgentCoordinator.SpawnAgentAsync - a batch mechanism exists and the real gap is shared context, not batching
---

# 5695 - what the ticket assumed vs what jengo-agi does today

## The ask
One agent session carries several eligible tasks through prioritize -> bucket (Someday/Soon/Next) -> refine -> quote -> plan, with code
doing routing/scores/permissions and the LLM only for ambiguity and estimates; per-step persistence, idempotent, resumable; dry-run and
budget knobs via MCP/UI; benchmark first, build only if there is a measurable gain. Siblings: 5692 (concurrency), 5693 (MCP parity),
5694 (timeout) - all three still backlog/refined when this was refined.

## What already exists (origin/develop, verified by reading, not by running)
- **Slot batching, tasks 1522/1791.** `OrchestrationService.CollectBatchMatesAsync` pulls up to `Orchestration:MaxTasksPerSession - 1`
  more queued tasks from the SAME board (any lane, since 1791) and passes them to `AgentCoordinator.SpawnAgentAsync(work, batchMates)`.
  Config: `MaxTasksPerSession` default 5 (clamped 1..20, appsettings.json), dashboard switch `batchProcessingEnabled` (default ON; OFF = pure
  single-task weighting).
- **But each mate is its own run.** The session loop works the primary and then each mate sequentially; every task gets its own
  `RunCorrelation` (own Claude process, session id, branch, log, own Type-derived prompt) - see the class comment in `RunCorrelation.cs`.
  So batching saves a worker slot and a poll cycle, NOT tokens: nothing is shared between the tasks of a batch. That is the gap 5695 is really about.
- **Lane passes are separate dispatches.** A task moving prioritize -> schedule -> refine -> quote -> plan is picked up once per lane, each time
  with the full startup prompt (see [[taskmanager-quotation-lane-pass-492]]:
  a "TODO"-labelled dispatch whose live status was `quotation backlog`).
- **Baseline data is partial.** `ExtractResultRunMetrics` (task 5360) stores cost, duration and model per run on `TaskOutcomeRecord`; token counts are
  parsed only on the chat path (`ChatCliResult`). A tokens-per-Planned-task benchmark needs token capture on dispatched runs first.
- **MCP does not expose the batch knobs.** `McpConnector.KnownSettings` lists boards/statuses/maxConcurrent/executionMode/cliModel/... but not
  `batchProcessingEnabled` or `MaxTasksPerSession` - same settings-schema drift family as [[jengo-agi-5693-mcp-parity-audit-refined-settings-schema-drift-overlay-only-rollback-raw-secret-snapshots]].

## Lane templates differ per board (matters for the pilot)
- Board 1 (Jengo AGI) is still on the OLD template: draft, backlog, needs input, refined, someday, soon, planned, blocked, todo, busy, ...
  No prioritized / next / quotation / planning lanes.
- Boards 3 (TaskManager) and 12 (Password Manager) have the NEW pipeline: prioritization backlog/input, prioritized, schedule backlog/approval,
  someday/soon/next, refined, quotation backlog/approval/ready, planning backlog, planned, plan blocked (board 12 also has "refinement ready").
  A batched-pipeline pilot and benchmark must run there, not on board 1.
- The quote step is already mechanical: every valid quote on board 3 = effort x a fixed rate (see the 492 note) - an obvious candidate for deterministic code.

## What the refined spec decided
- Benchmark first (two matched samples >= 10 tasks, same new-template board; metrics from the ticket), explicit go/no-go comment, default
  threshold >= 25% lower cost per Planned task with no extra gate violations and no worse accuracy/rework (my default - the ticket only said "measurable").
- Everything else is "(if go)" Done-when. Suggested two PRs: benchmark, then runner. #5694 is a soft prerequisite (longer runs vs the 30-minute kill:
  [[jengo-agi-5694-fixed-30min-agent-timeout-kill-path-discards-log-progress-aware-watchdog-refined]]).
- Scores: value 21, effort 21, urgency 5, risk 40, intent_confidence 62.

## Reuse
For any "save tokens by batching" or "one session, many tasks" ticket: (1) grep `MaxTasksPerSession` / `batchProcessingEnabled` first, (2) check whether the
mechanism shares context or only a slot, (3) check the board's lane template before assuming a lane exists, (4) if no measurement exists, make the
measurement the first deliverable. The refined description hit the 2485-char cap twice on trimming (3169 -> 2442): write the Done-when list short first.
