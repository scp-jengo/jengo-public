---
title: TaskManager 5738 - swimlane rename triaged V8/E5/U8/IC72; my rationale comment said "moved to prioritized" before the status PUT, which the write-time hold then refused (order: scores, read hold, comment, status)
source: JengoWork task 5738 (board 3, TaskManager), dispatched with a TODO-labelled implement prompt while the task sat in `prioritization backlog`, 2026-10-18
type: pattern
date_integrated: 2026-10-18
tags: [taskmanager, jengowork, prioritization-lane, triage, advance-hold, intent-confidence, swimlanes, phase-type, 5265, 5403, 5426]
relevance_to_jengo: whoever triages in a score-first lane (order of calls, so no comment claims a move that gets refused); whoever refines 5738 needs the coupling map and the open naming question
---

# What happened

- Live status beat the prompt label again (same trap as 5799, 5534, 5395): the lane directive in the task description ("set Value, Effort, Urgency and Intent Confidence ... move to prioritized, or prioritization input if a question blocks it") was the job. No worktree, no PR. The description itself says "do not execute before the open decision in the epic is settled", and the epic comments say the task stays blocked until WF-1..WF-5 land (WF-2/WF-3 busy, WF-4/WF-5 still in prioritization backlog).
- The task already carried scores (V5 / E3 / U8 / IC78) from before. Re-scored from this session's own reading: V8 / E5 / U8 / IC72. IC fell because the description is stale (`refinement_status: stale`): it shows the older bare-name table (backlog/input/approval, phase header carries the phase) while the owner's meeting comments on the epic (27158, 27166) and the Agent-A comment on the task fix phase-prefixed lane names, with one ambiguity: the first prioritize lane is written as "(backlog)" in 27166 but every other lane is `<phase> <type>`.
- My mistake: I wrote the PUT of the four scores, then POSTed the rationale comment containing "moved to prioritized", then PUT status. The score PUT had already tripped the write-time hold (`advance_hold_stage: prioritize`, `intent_confidence 72 < threshold 80`, server comment "[CONFIDENCE] ... parked for human approval"), so `PUT status=prioritized` came back HTTP 200 with an `err` body (not a 403 and not a 422 here), the task stayed put, and my comment was false. JengoWork cannot delete comments (405), so a correction comment was needed.
- Exit used (precedent 5799): correction comment that leads with `**What I need from you:** ...` (98 chars), then `PUT status="prioritization input"` accepted with the hold still set; server then auto-posted `[HUMAN-INPUT] ... nobody is assigned (the agent was unassigned)`.

# Rule

In a score-first lane the order is: (1) PUT the scores, (2) read `advance_hold_stage` / `advance_hold_reason` and `.status` off THAT response, (3) only then write the one rationale comment, worded for the outcome that is certain (IC under 80 = hold, plan the input-lane ask in the same comment; IC at or above 80 = prioritized), (4) PUT the status and read the body for `err`. Never narrate a move before its PUT body is read.

# Triage content for refinement of 5738

- Name coupling is the real effort: 154 literal lane-name hits in 29 C# files of TaskManager.Api on develop (SchedulingTransitionGraph keys on `prioritized`/`next`, QuotationTransitionGraph on `quotation backlog`, VerifyGateService.CommentGateLaneNames, WorkflowStageResolver, WorkflowActionCatalog), and jengo-agi plus every agent prompt use the status names. Renaming board 3 before WF-2 (dispatch on phase_type/lane_type) and WF-4 (gates on phase_type) would break the orchestrator that runs on that board.
- Template side is the established pattern: DefaultBoardFactory freezes the previous generation under its own name and adds a new default (v2.3 is current; SeedTemplate never mutates an existing row), so the canonical set becomes a v2.4 template plus a frozen V23Lanes.
- Board 3 migration is a one-off against the live board, board 3 deploys straight to production so the deployment-type lanes stay off there; decisions still to confirm at refinement: fate of `plan blocked`, `feedback` (-> execute input/approval per 27166), `blocked` as a flag.

# Links
- taskmanager-5799-triage-low-intent-trips-write-time-advance-hold-403-forward-move-park-at-prioritization-input-projects-hierarchy-overlap.md
- taskmanager-confidence-hold-fires-late-write-time-covers-only-prioritize-refine-lanes-sweep-starts-at-todo-5531.md
- taskmanager-advance-hold-5265-403s-agent-forward-move-review-loops-until-human-clears-watchdog-4454.md
