---
title: TaskManager 5811 (WF-8) - a TODO-labelled dispatch at prioritization backlog is a score-first pass; an honest intent_confidence below 80 parks the task at the score write, so the "moving to prioritized" line in the rationale comment must wait for the status PUT
source: JengoWork task 5811 (board 3, TaskManager), session agent-6b4e07, 2026-10-18
type: discovery
date_integrated: 2026-10-18
tags: [taskmanager, jengowork, prioritization-lane, confidence-hold, intent-confidence, dispatch-label, phase-type, wf-series, agent-b-claim]
relevance_to_jengo: any session dispatched as TODO on a task whose live status is `prioritization backlog`; whoever schedules or implements WF-8 (handlerset per phase_type)
---

# 5811 - WF-8 AGI: handlerset per phase_type + per-type default instructions + permission scoping

## What happened
- Task created 10:22 in `ready` (ChatGPT connector key), claimed 10:33 by a comment ("CLAIMED door Agent-B ... AGI-dispatcher: do NOT pick this up autonomously, wait for WF-2"). At 14:15:43 it moved `ready` -> `prioritization backlog` and a TODO-labelled session was dispatched 3 s after the assignment row.
- The dispatch prompt said "implement"; the transition context carried the real lane text (score, rationale comment, exit to `prioritized` / `prioritization input`). Same dispatch-label trap as 5534, 5395, 5466: the live status decides, not the TODO label. No worktree, no code, no PR.
- Scores were already attached (value 13, effort 13, urgency 8, intent 78). I kept the first three and lowered intent to 70 (4 genuine ambiguities, listed in the comment).

## The gate that bit
- The PUT of `intent_confidence: 70` echoed 200, and within the same second the server wrote `[CONFIDENCE] intent_confidence 70 < threshold 80: parked for human approval in 'prioritization backlog'` (default threshold `ConfidenceAutomationService.DefaultThreshold = 80`) and set `advance_hold_stage = prioritize`.
- The following `PUT status=prioritized` returned **HTTP 403** with an `err` body (not the 200-with-err shape the done/closed lanes use): "held for human approval ... agents cannot advance it until a human approves".
- My rationale comment had already said "Moving to prioritized". It could not be deleted (comment DELETE is 405 on JengoWork), so a one-paragraph correction comment was needed.

## Reusable
1. In a score-first pass, write the scores FIRST, then read the PUT echo / `advance_hold_stage` (or re-GET the task) BEFORE writing the rationale comment. If a hold appeared, say "parked for human approval at 70 < 80" in the first comment instead of announcing a move. One comment instead of two.
2. Never raise the score to 80 to get past the hold: the hold is the mechanism routing a genuinely unclear / claimed task to a human. Report it and stop.
3. An existing score in the lane is not sacred when you own the lane: keep what you agree with, change only the field where your own judgement differs (intent_confidence), send only that field.

## WF-series facts (2026-10-18, for whoever picks WF-8 up)
- WF-1 (5805, phase_type on WorkflowPhase, `PhaseTypes.cs`) is merged (PR #515). WF-2 (5806, handler-dispatch op on (phase_type, lane_type)) was `busy`. WF-9 (5812) has PR #517 open. No branch/PR/worktree for 5811.
- Base to generalize: `docs/state-handlers.md` + `AutomaticStateHandlers.cs` (Refinement and Quotation only, handler trigger + `StateHandlerRun` + `handler-outcome` / MCP `report_handler_outcome`, `allowedLanes` authority envelope, seeded instructions only when the lane has none). jengo-agi has no consumer of the `stateHandler` envelope yet (documented known limit), so WF-8's AGI half is the adapter, not a new engine.
- Open design questions put to the owner in the comment: where the registry lives (JengoAGI per the text, API refusal in TaskManager), final WF-2 dispatch shape, whether #5304 carries a role concept, which rules the rule-based prioritize handler uses.
- `AGENT_COORDINATION.md` (named in the claim comment) is not in jengo-knowledge-private origin/main (only WORKFLOW_DESIGN / IMPLEMENTATION_PLAN / BACKWARD_MOVEMENT_MAP there); the coordination channel is outside what this host can read.

## Links
- taskmanager-5534-todo-dispatch-at-prioritization-backlog-task-raced-to-refined-refinement-assumed-vue-stack.md
- taskmanager-5561-board-lane-order-drift-stored-sortorder-appended-lanes-and-hold-parks-low-intent-scored-task.md
- taskmanager-confidence-hold-fires-late-write-time-covers-only-prioritize-refine-lanes-sweep-starts-at-todo-5531.md
