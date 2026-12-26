---
title: jengo-agi 5951 sprint gate - assignment only takes planning-backlog tasks, so an "active sprint required on every lane" rule strands review/testing tasks and stalls boards with no active sprint
source: JengoWork task 5951 (Jengo AGI board 1), refinement session 2026-10-19
type: pattern
date_integrated: 2026-10-19
tags: [jengo-agi, taskmanager, sprint-plan-lock, dispatch-gate, refinement, fail-open]
relevance_to_jengo: any gate that keys agent dispatch on sprint membership must be scoped to the sprint ENTRY lane and must fail open when the board has no sprint in play; the literal reading of "pickup only for tasks in an active sprint" would halt the AGI's own board today
---

# The ask

Task 5951: make the orchestrator sprint-aware. On boards with board_mode=sprint the AGI works up to the
plan-ready boundary, picks up execution only for tasks in an active sprint, never assigns to a started
sprint and never moves a sprint task back into the planning half (mirror of TaskManager SprintPlanLock,
errCode sprint_locked).

# What the code and live data say (checked, not assumed)

- jengo-agi has no sprint logic at all (git grep on origin/develop: only prompt text and a phase-handler
  blurb). Dispatch chokepoints: the JengoWork poll in OrchestrationService, the on-demand dispatch in
  Program.cs (next to TaskBoardStatuses.DispatchRefusalReason), TransitionExecutorService; refusal codes
  live in DispatchRefusal.
- Data the AGI can read without any TaskManager change: GET /api/boards/{id} -> boardMode,
  GET /api/tasks/{id} -> sprintId/sprintName, GET /api/boards/{id}/sprints -> status planning|active|closed.
  The v2 shim task payload carries no sprint field.
- BoardMode defaults to sprint, so the gate touches nearly every board (the 5262 note counted 79 live boards,
  zero sprints). Board 1 today: boardMode sprint, 6 sprints all closed, lanes are the legacy untyped ones
  (planned/todo), no "plan ready" lane; its two review tasks and the testing queue have no sprint.
- SprintAssignRefusal (both planning and active sprints) only accepts tasks from the planning backlog, so a
  task already in todo/review/testing can never be assigned afterwards.

# The trap

Reading "execute-side pickup only for tasks in an active sprint" literally (every execute lane) would
(1) stall board 1 entirely, because no sprint is active, and (2) strand every review/testing/feedback task
without a sprint forever, because assignment cannot reach them. Scope the hard requirement to the
execute ENTRY (todo), treat kanban boards and boards with no planning/active sprint as ungated, treat a
closed sprint as no sprint, and fail open on any lookup error. The "plan ready" lane of the typed v2 workflow
holds already-assigned tasks; the legacy planned lane is the planning backlog - resolve by phase type first,
PhaseName/lane name as fallback, exactly like SprintPlanLock.EffectivePhaseType.

# Left open (flagged on the task)

- TaskManager still lets a human add a planning-backlog task to a RUNNING sprint (policy 5847 allows it, the
  ledger flags it as mid-sprint). The meeting quote ("we shouldn't be able to add things to a sprint if work is
  started") may want that closed too - a TaskManager decision, not part of 5951.
- Agents reach assign_task_to_sprint through MCP, outside the AGI process, so the AGI side can only forbid it in
  the prompt; the server-side guard is the real backstop.
