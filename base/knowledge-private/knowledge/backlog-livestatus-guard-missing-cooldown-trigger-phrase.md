---
title: BACKLOG LIVE-STATUS GUARD stop instruction never emitted a cooldown-extension trigger phrase
source: task 869ecbkv7 (whatsappbridge) — 2026-07-31
type: pattern
date_integrated: 2026-07-31
tags: [orchestration, jengo-agi, live-status-guard, backlog, cooldown, anti-pattern]
relevance_to_jengo: Same root cause as the well-documented TODO/REVIEW re-queue loop, but on the BACKLOG dispatch path — the fix that already existed for REVIEW was never carried over.
---

# BACKLOG LIVE-STATUS GUARD stop instruction never emitted a cooldown-extension trigger phrase

## Core Claims

1. `AgentCoordinator.IsSilentExitSignal(output)` extends a task's cooldown by 30 days only if
   the agent's process stdout contains one of a fixed set of phrases: `"silent exit"`,
   `"exited silently"`, `"re-queue-loop protocol"`, `"already-shipped"` + `"no action"`,
   `"duplicate re-queue"`, or a `HUMAN_ONLY:` sentinel.
2. `BuildReviewTaskPrompt`'s LIVE-STATUS GUARD (stale REVIEW-workType race) already embeds the
   exact phrase `"silent exit per re-queue-loop protocol"` in its quoted stop-and-exit template
   — see `orchestrator-review-status-reque-loop.md`.
3. `BuildBacklogTaskPrompt`'s own LIVE-STATUS GUARD (stale BACKLOG-workType race, added
   2026-07-20 per task 869e6mxhj) only said "Exit cleanly with a one-line reflection log citing
   the live status + orderindex evidence... take no ClickUp action" — descriptive guidance with
   no literal template, and critically no substring matching any `IsSilentExitSignal` phrase.
4. Result: an agent that correctly follows the BACKLOG guard's instructions (stop, don't touch
   ClickUp, write a one-line reflection log) still leaves the orchestrator's cooldown
   unextended. The task's cooldown resets on the next status-change check and it re-fires on
   the next poll cycle — the exact wasted-cycle bug the REVIEW-flow fix was built to prevent,
   just unpatched on a sibling prompt.

## Discovery Context

Task 869ecbkv7 ("Persist all incoming WhatsApp messages durably") was dispatched as
`ClickUpTask_BACKLOG` work. Live GET showed status `review` (orderindex 7, list
901216032573), far past `refined` (orderindex 1) — PR #36 was already merged and deployed to
prod (comment timestamped 2026-07-31 ~12:49 UTC, Messages table self-healed, GET
`/api/wa/messages` verified live). Textbook LIVE-STATUS GUARD stop case. Followed the
guard's literal instructions and then checked whether doing so would actually suppress
re-dispatch — it would not have, absent this fix.

## Fix Applied (2026-07-31)

`AgentCoordinator.cs`, `BuildBacklogTaskPrompt`'s LIVE-STATUS GUARD block: the stop-and-exit
instruction now gives an explicit quoted template embedding `"silent exit per re-queue-loop
protocol"`, and explicitly tells the agent to also say that same line as its closing summary
(not only write it to the reflection log file) — `IsSilentExitSignal` scans stdout, not the
log file. Verified with `dotnet build -c Debug` (0 errors), committed `4b4caf0` on
`develop`, pushed.

## Implications for Jengo

- When a fix ships for one `Build*TaskPrompt` variant of a shared bug class (TODO/REVIEW/
  BACKLOG all have their own AUTO-BLOCKED / LIVE-STATUS GUARD copies), check the sibling
  prompts for the same gap before assuming the class is closed. `grep` for the literal
  non-triggering phrase (`"AUTO-BLOCKED honored; no action"` also appears verbatim in the TODO
  and REVIEW prompts, lines 946/1665/3206 — not yet verified whether that specific one matters,
  since `blocked` status falls outside the todo/review/backlog workType switch; flagged but not
  fixed this session, out of scope for this task).
- The general lesson: a "stop and log, take no action" instruction is not free of side effects
  on a polling orchestrator. If the orchestrator's re-dispatch suppression is driven by a
  stdout string match, *any* stop-instruction block must embed that string, not just describe
  the desired outcome in prose.

## Connections to Existing Knowledge

- `orchestrator-review-status-reque-loop.md` — the original REVIEW-flow fix this one mirrors.
- `jengoagi-orchestrator-requeues-already-shipped-tasks` (session auto-memory, 73rd+ occurrence
  log) — this is functionally the 74th+ occurrence, but on the BACKLOG dispatch path rather
  than TODO.

## Actionable Takeaways

- Future sessions hitting a LIVE-STATUS GUARD or AUTO-BLOCKED stop on any workflow: check that
  your final response text actually contains a phrase `IsSilentExitSignal` recognizes, don't
  just trust the prompt's literal wording.
- Worth a follow-up sweep across all `Build*TaskPrompt` variants for the same class of gap
  (three confirmed instances of the non-triggering `"AUTO-BLOCKED honored; no action"` phrase
  alone) — not done here to stay scoped to the task at hand.
