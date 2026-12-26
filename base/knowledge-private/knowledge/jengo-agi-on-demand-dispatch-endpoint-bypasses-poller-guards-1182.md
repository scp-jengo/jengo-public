---
title: jengo-agi's on-demand dispatch endpoint bypasses guards added to the poller path
source: task 1182 review, PR #144 (<github-org>/jengo-agi)
type: pattern
date_integrated: 2026-09-04
tags: [jengo-agi, orchestration, parallel-path, guard-coverage, self-referential]
relevance_to_jengo: jengo-agi is Jengo's own dispatch engine — a guard gap here directly
  affects which tasks Jengo itself picks up.
---

# jengo-agi has TWO independent agent-spawn entry points; a new safety guard on one doesn't cover the other

## Core Claim

`AgentCoordinator.SpawnAgentAsync(WorkItem)` is jengo-agi's single spawn chokepoint, but
it has (at least) two callers that reach it through entirely separate code paths with
different pre-checks:

1. **The scheduled poller** (`OrchestrationService.PollForWorkAsync` →
   `ProcessWorkQueueAsync`) — enqueues from ClickUp/JengoWork list snapshots, applies a
   growing stack of rule-based guards before spawn (cooldown, capacity, human-owned
   status, human-assignee pickup guard, live-status re-check, PR-already-merged
   short-circuit).
2. **The on-demand dispatch API** (`POST /api/tasks/dispatch`, task 888 — the "Start
   Jengo now" button's backend) — fetches the task fresh by id, then calls
   `SpawnAgentAsync` directly. Its own code comment explicitly says an on-demand request
   "overrides the poller's own status filtering" — it was BUILT to skip filters, by
   design.

Task 1182 added a human-assignee pickup guard (re-fetch the task live immediately before
spawn, skip if any non-self assignee is present) to path #1 only. Path #2 never checks
`task.Assignees` at all.

## Why This Wasn't a Review Blocker Here

The on-demand endpoint requires a shared dispatch API key and is triggered by an explicit
human action (a UI button click), not the automated background race task 1182 was filed
to close (a human assigning a task to themselves to "park" it, then the *poller*
picking it up moments later from a stale snapshot). Bypassing a status/assignee filter on
an EXPLICIT human request is arguably correct behavior for that endpoint, not a gap.

## Implication For Future Guards

The next safety guard added to `OrchestrationService`'s poll/queue path (rate limits,
board allow-lists, a future "don't touch this project" flag, etc.) will have the exact
same blind spot unless deliberately mirrored into `/api/tasks/dispatch`. Before shipping
any new pre-spawn guard in jengo-agi, grep `SpawnAgentAsync(` for every caller (currently:
`OrchestrationService.ProcessWorkQueueAsync`, `Program.cs`'s `/api/tasks/dispatch` and
`/api/test-integration`, `WhatsAppOutboundRunner`) and decide explicitly, per guard,
whether it should also apply to the on-demand/webhook paths — don't assume "I added it to
the poller" means "no task can be spawned without it."

## Connections to Existing Knowledge

This is a self-referential (jengo-agi's own architecture) instance of the general
**PARALLEL-IMPLEMENTATION-PATH-UNGATED CHECK** and **GATE-CONFIGURATION-WRITE-PATH-
UNPROTECTED CHECK** patterns already documented in the review-task prompt (a client-
platform PR #753/#769, taskmanager task 2) — same shape (a new gate applied to only one
of several ways to reach the same effect), different codebase. Worth keeping a
jengo-agi-specific note since this is the orchestrator that dispatches Jengo itself.

## Actionable Takeaways

- When reviewing ANY future jengo-agi PR that adds a pre-spawn guard, check whether
  `/api/tasks/dispatch` and `/api/test-integration` need the same check.
- Not itself a CHANGES REQUESTED finding for task 1182 (different threat model, human-
  triggered vs. automated race) — flagged as a follow-up in the task 1182 review comment
  instead.
