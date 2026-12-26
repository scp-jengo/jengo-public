---
title: TaskManager 6213 - visual workflow configurator, prioritize pass (V8/E21/U5/IC75); where transition truth lives today
source: JengoWork task 6213, meeting 0XWLF7 (2026-10-21), taskmanager origin/develop 04f31136
type: discovery
date_integrated: 2026-10-21
tags: [taskmanager, jengowork, workflow, transitions, prioritize, scoring]
relevance_to_jengo: refinement/mockup sessions for 6213 (and board-type workflows 5674/6192) need to know the transition logic is code, not data, before sizing or designing the editor
---

# Task 6213 prioritize pass

Ticket (from the owner's 0XWLF7 design session, transcript lines ~382-514, local 18:26-18:34): one generic transition mechanism configured in a full-screen Draw.io-style editor (lanes/phases as nodes, arrows = transitions, double-click a node for its lane options). It must replace the per-phase transition graphs AND the per-swimlane "default transitions" button sets AND the separate Move-to list, and it drives human quick buttons plus what agents may call via API/MCP. Example rule: from Acceptance only "back to planning" and "done". the owner asked for a design/mockup first.

Scored V8 / E21 / U5 / IC75 (comment 31768). Whole mechanism = E21; the mockup alone is about E3, so the schedule step should release the mockup as its own slice. Open points left for refinement: nodes = lanes grouped by phase (assumed), migrate the hardcoded graphs in the first build or not, agent API/MCP enforcement in the same slice or not.

## Where transition truth lives today (read from origin/develop, not the base checkout)

- Hardcoded C# graphs in `TaskManager.Api/Services/`: `RefinementTransitionGraph`, `SchedulingTransitionGraph`, `QuotationTransitionGraph`, `TerminalWorkflow`, `BackwardTransitionMap` (plus `TransitionGraphGuard` / `TransitionGraphReconciler`).
- Per-lane data: `Swimlane.DefaultTransitionsJson` (Entities.cs) and a board-level `DefaultTransitionNamesJson`; edited in `frontend/src/LaneSettings.tsx`.
- About 43 server files reference at least one of these (ConfidenceAutomationService, DefaultBoardFactory, WorkflowActionService/Scopes, TransitionEventService, controllers).
- A Workflow Editor already exists (task 5812 / WF-9): `frontend/src/workflowEditor/*` with `GET/PUT /api/boards/{id}/workflow` (`BoardWorkflow.cs`). It edits phases and lanes as cards, NOT transitions, and `frontend/package.json` has no graph/canvas library. So the configurator is: transition data model + graph canvas + rewiring consumers + migrating the hardcoded graphs.
- Sibling bug 6007 (confusing lane-transition button list) got a partial fix (PR #593: Force-move picker grouped by phase); it does not remove the second mechanism.

## Gotchas hit in this session

1. `C:\projects\taskmanager` (base checkout) is on a stale `main` (PR #119 merge). A grep there shows no `workflowEditor` dir and a 257-line LaneSettings. Use `git fetch origin develop` then `git ls-tree` / `git show origin/develop:<path>`.
2. Score pass mechanics on board 3 (task arrived with all four scores null): PUT `{"value":8,"effort":21,"urgency":5,"intent_confidence":75}` stored exactly as sent (scale values) and left the status at `prioritize backlog`; the rationale comment alone did not move it; `PUT status="prioritize ready"` answered with status `schedule backlog` (chain advance), no `err`. `GET /api/items/6213/handler-runs` was `[]` for the `created-6213-...` correlation id, so no handler outcome to report.
3. A `python print()` of a task name containing an arrow or em dash crashes on this host's cp1252 stdout; set `PYTHONIOENCODING=utf-8` for board scans.
