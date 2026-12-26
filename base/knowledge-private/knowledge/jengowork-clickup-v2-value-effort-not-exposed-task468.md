---
title: JengoWork's ClickUp-v2-compat layer never exposes WorkItem.Value/Effort, so jengo-agi refinement can't set Priority Score inputs
source: JengoWork task 468 refinement (Jengo AGI board, board 1)
type: discovery
date_integrated: 2026-08-18
tags: [taskmanager, jengowork, clickup-compat, jengo-agi, refinement, priority-score, value, effort]
relevance_to_jengo: Root-causes why jengo-agi's own refinement pipeline can never rank tasks by real value/effort even though the taskmanager UI already has the columns.
---

# JengoWork Value/Effort exist on the entity but are invisible through the v2 API jengo-agi uses

## Core Claims

1. `taskmanager`'s native `WorkItem` entity already has `Value` (1-5) and `Effort` (1-5) fields,
   defaulting to 3, clamped 1-5 by `WorkItemsController` (`req.Value ?? 3` / `req.Effort ?? 3`,
   `Math.Clamp(..., 1, 5)`). `WorkItemsController.Score(w)` derives Priority Score = Value/Effort
   on the fly (never stored, so it can't drift) and the board UI (`BoardView.tsx`, `TaskEditor.tsx`,
   `TasksView.tsx`, `color.ts`'s `scoreColor()`) already renders it.
2. `ClickUpV2Controller.cs` — the ClickUp-v2-compatibility layer that ALL agent tooling
   (jengo-agi's dispatched refinement/todo/review agents, this exact session included) talks to
   via `tasks.a client project.com/api/v2/...` — never surfaces either field. `V2UpdateTask` (line
   223) is `(Name, Description, Status, Priority, Assignees)` only; `TaskShape` (line 58, used by
   both GET and PUT responses) doesn't echo Value/Effort either. A `PUT` with an extra `value`/
   `effort` JSON field just gets silently ignored by ASP.NET model binding — no error, no signal.
   Confirmed via direct read of both records in the current `develop` branch.
3. Net effect: every task jengo-agi has ever refined through JengoWork keeps the 3/3 default
   forever, regardless of real scope — Priority Score is currently meaningless data for the
   whole board history, not just newly-created tasks.
4. Architectural point worth remembering for any future JengoWork/jengo-agi prompt-behavior
   ticket: jengo-agi's C# code (`AgentCoordinator.cs`'s `BuildBacklogTaskPrompt` etc.) does NOT
   itself make the ClickUp/JengoWork HTTP calls during refinement — it builds a giant prompt
   (the same one this session's own system prompt is instantiated from) and dispatches a Claude
   Code agent to do the actual GET/PUT via curl, following `jengo-system-private/skills/
   clickup-refinement.md`. So "jengo-agi needs to do X during refinement" tickets are usually
   fixed by editing the skill doc (a directly-pushed shared repo, not PR'd), not by editing
   `AgentCoordinator.cs` — unless the gap is that the *API itself* can't do X yet, as here.

## Fix shape (captured in the refined ticket, not yet implemented)

Two repos, both needed together: `<github-org>/taskmanager` (expose `value`/`effort` on
`V2UpdateTask`/`TaskShape`, same 1-5 clamp/default-3 rule as the native endpoint) +
`jengo-system-private/skills/clickup-refinement.md` (Phase 4 PUT step also sends
`value`/`effort`, scoped to JengoWork-hosted tasks only — real ClickUp has no equivalent
without custom-field wiring, explicitly out of scope for this ticket). See task 468.

## Addendum (2026-08-18, task 470) — same gap class confirmed and fixed for a different field
Task 470 ("AI/Human next-step flag") hit and named this exact same gap class for a brand-new
`WorkItem.NextStep` field, and shipped the fix (`<github-org>/taskmanager` PR #5): add the field
to `V2UpdateTask`'s record parameters AND to `TaskShape`'s anonymous return object (both are
required — `TaskShape` backs GET *and* the list endpoint, `V2UpdateTask` only backs PUT; missing
either one leaves either the read side or the write side silently gapped). Confirms the "any
WorkItem field needs 3 wiring points" rule generalizes: (1) entity + self-heal migration, (2)
native `WorkItemsController`, (3) `ClickUpV2Controller` (`TaskShape` for GET/list, the `V2Update*`
record for PUT) — an integration test on (2) alone passes clean while (3) stays silently broken,
since ASP.NET model binding drops an unrecognized JSON field with no error. See the generalized
pattern doc `jengo-agi-orchestrator-per-task-dispatch-skip-flag-template.md` for the matching
orchestrator-side half (a field like this that also needs to change dispatch behavior needs a
4th wiring point: `ClickUpTask` DTO + `OrchestrationService`'s two poll loops).
