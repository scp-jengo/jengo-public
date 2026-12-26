---
title: Task 5720 (tasks hang in plan/prioritize lanes) - root cause is refused handler fires (startup gate = 1 slot) whose 5 retries run out; nothing restarts them
source: JengoWork task 5720 (board 1, backlog refinement, 2026-10-17), meeting U3MC9M seq 122-124
type: pattern
date_integrated: 2026-10-17
tags: [taskmanager, jengo-agi, transition-contract, trigger-log, refused-capacity, startup-gate, 5524, 5528, automated-lane, refinement]
relevance_to_jengo: "tasks hang in lane X" on a governed board - read GET /api/boards/{id}/trigger-log and the [AUTOMATION] comments BEFORE reading lane logic; most of it is capacity refusals, not missing handlers.
---

# Symptom
the owner (meeting U3MC9M): many tasks hang in plan/prioritize/plan-ready, "not processed by Jengo HCI".

# Findings (live, 2026-10-17)
- Only board 3 has automated early lanes (`prioritization backlog`, `quotation backlog`). jengo-agi polls only backlog/todo/review (project-configuration MonitoredStatuses), and board 3 has no lane named `backlog`, so the lane-entry webhook is the ONLY trigger.
- `GET /api/boards/3/trigger-log`: 45 of the last 50 fires `refused_capacity`; bodies show `activeSlots=1/8, effectiveMax=1, startupGateLifted=False`. jengo-agi had restarted at 06:59 UTC and `AgentCoordinator.TryAcquireSlot` caps at 1 slot until the first task completes. One refusal was "dispatch delayed: overlapping files" for a scoring-only handler.
- Task 5524 retries 5 times with backoff, then writes an `[AUTOMATION]` comment and waits for a human. Five tasks (5685, 5686, 5700, 4972, 5709) were parked that way. Queue-on-agent-side is 5528 (refined, unbuilt).
- `planned` has no handler by design; tasks there are not stuck.

# Mechanics
- Read the `[AUTOMATION]` comment text on a parked task: it names the last error and the manual retry route (`POST /api/boards/{id}/trigger-log/{logId}/retry`).
- A task fetch right after a PUT can come back empty once (transient); re-GET before concluding anything.

# Outcome
Spec rewritten (restart sweep, startup-gate timer, no overlap rule for non-code handlers, visible reason), hard predecessor 5528, refined, ic 72.
