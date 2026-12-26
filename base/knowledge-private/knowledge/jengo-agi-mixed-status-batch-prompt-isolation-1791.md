---
title: Mixed-status batching in jengo-agi is prompt-safe by construction
source: task 1791 (JengoWork board 1, Jengo AGI)
type: discovery
date_integrated: 2026-09-07
tags: [jengo-agi, orchestration, batching, prompt-dispatch]
relevance_to_jengo: documents why relaxing OrchestrationService.IsBatchMate to allow mixed
  lanes (backlog/todo/review) on the same board did NOT need any change to prompt building —
  and names exactly which field would have been the trap if the architecture were different
---

# Mixed-status batching in jengo-agi is prompt-safe by construction

## Core Claims

1. `AgentCoordinator.SpawnAgentAsync` iterates `sessionWorks` (primary + batch mates) and calls
   `ExecuteClaudeCodeSessionAsync(agent, current)` per task, where `current` is that task's OWN
   `WorkItem` — never the primary's.
2. `ExecuteClaudeCodeSessionAsync` builds the dispatch prompt via
   `BuildDispatchPrompt(work, ...)` using its own `work` parameter (`current` from the caller),
   which reads `work.Type` to select the per-status prompt builder (TODO/REVIEW/BACKLOG/WATCHDOG).
3. `AgentInstance.Type` is set ONCE, at agent creation, to the PRIMARY's `Type` — it is a
   dashboard/logging label, never read by the prompt-building code path.
4. Therefore: a batch that mixes lanes (one backlog task + one todo task + one review task, all
   from the same board) was already structurally guaranteed to dispatch each task through its
   own correct prompt, with zero risk of "instruction bleed" — the mechanism that would have
   caused bleed (reading `agent.Type` or the primary's `Type`/`Status` inside the per-task
   prompt build) simply does not exist in this codebase.

## Key Concepts

- **Batch primary vs. batch mate**: the primary is the task `ProcessWorkQueueAsync` selects to
  drive the session's `AgentInstance` metadata (dashboard title, `CurrentWork` at spawn time);
  mates ride along in the same OS-level session but are otherwise independent per-task
  dispatches (own self-assign, own prompt, own log file, own post-session gates).
- **Per-task WorkItem.Type**: the field that actually decides which prompt builder runs
  (`ClickUpTask_TODO` / `_REVIEW` / `_BACKLOG` / `_WATCHDOG`). Each `WorkItem` in `sessionWorks`
  carries its own value, set at enqueue time in `PollForWorkAsync` from that task's own live
  status — never overwritten by batching.

## Key Relations

- `IsBatchMate` deciding whether tasks CAN batch is orthogonal to whether they SHOULD produce
  mixed prompts once batched — the former was relaxed in task 1791, the latter was never at risk
  because of claim 3 above.
- `AgentInstance.Type` (dashboard label) is decoupled from `WorkItem.Type` (dispatch key) by
  design; a batch session's dashboard label reflects only the primary, which is a cosmetic
  imprecision, not a functional bug (grepped: `agent.Type` has no other reader in `Services/*.cs`
  besides its own assignment).

## Implications for Jengo

- Any FUTURE change that adds a new mate "type" (per the existing task-1522-review warning
  about the stale-`LogFilePath` bug) should re-verify this same invariant holds: prompt
  selection must always read the CURRENT loop item's own `Type`/`Status`, never a
  session-level/primary-level field. If a future refactor ever moves prompt construction to read
  from `agent.*` instead of the per-iteration `current` variable, mixed-lane batching would
  silently start bleeding one task's instructions into another's with no compiler or test
  signal (none of the existing tests exercise the full `SpawnAgentAsync` loop end-to-end — only
  the pure `IsBatchMate`/`SelectPrimaryFromBusiestBoard` rules are unit-tested).
- When reviewing or extending any `AgentCoordinator.SpawnAgentAsync` batching change, grep for
  `agent\.Type\b`/`agent\.Status\b` reads inside the per-task loop as a structural smell check
  before assuming prompt isolation is safe — don't just re-derive it from scratch every time.

## Connections to Existing Knowledge

- Builds on task 1522's same-board-and-lane batching (PR #149) and its own review-fix note about
  `agent.LogFilePath` being a shared mutable field reset per-iteration — the same
  shared-mutable-field failure class this doc rules out for `Type`/prompt-building.
- See `jengo-agi-viaproxyitemkey-anti-pattern-recurs-audit-whole-file-1742.md` for the general
  pattern of "a shared/session-level field masquerading as per-item state" recurring across this
  codebase — worth an eventual whole-file audit of `AgentInstance` fields for the same class of
  risk.

## Actionable Takeaways

- No prompt-builder code changes were needed for task 1791 (mixed-status board batching) — only
  `IsBatchMate` (relax the Status equality check) and a new pure board-ranking helper
  (`OrchestrationService.SelectPrimaryFromBusiestBoard`).
- Future batch-mate-type expansions get a free correctness check by grepping
  `AgentCoordinator.cs` for any `agent.Type`/`agent.Status` read added inside the per-task
  dispatch loop — that would be the regression to watch for, not anything in
  `IsBatchMate`/`CollectBatchMatesAsync` itself.
