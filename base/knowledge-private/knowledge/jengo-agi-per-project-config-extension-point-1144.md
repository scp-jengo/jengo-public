---
title: jengo-agi per-project config extension point is KnownProjectContextService, not AgentCoordinator
source: task 1144 (JengoWork board 1, refinement session)
type: discovery
date_integrated: 2026-09-01
tags: [jengo-agi, project-configuration, refinement, prompt-building]
relevance_to_jengo: names the correct hook for any future ticket that wants a new per-project setting to reach dispatched agent sessions
---

# jengo-agi per-project config extension point

## Core Claims
1. `MonitoredProject` (`Services/ProjectConfiguration.cs`) is the per-project config record; it already has free-form fields like `Description`, editable on the dashboard's Projects tab (`wwwroot/index.html`) via `saveProject(p)` on blur, saved through `PUT /api/projects/{listId}` (`Program.cs`), which deserializes the request body straight into `MonitoredProject` with `PropertyNameCaseInsensitive = true` — a new string field needs zero backend mapping code, just the property + the UI textarea.
2. `KnownProjectContextService.BuildContextBlock` is the ONE place that turns `MonitoredProject` fields into text every dispatched agent session sees — it is prepended to the prompt for every task type (`ClickUpTask_TODO`, `_BACKLOG`, `_REVIEW`, `_WATCHDOG`, ...) from a single call site in `AgentCoordinator.cs`, right after the task-type prompt switch.
3. Today the Definition of Ready (used in `BuildBacklogTaskPrompt`) and Definition of Done (used across `BuildTodoTaskPrompt`/`BuildReviewTaskPrompt`) are hardcoded once, identically, for every project — in `AgentCoordinator.cs` and in `jengo-system-private/skills/clickup-refinement.md`. No per-project override existed as of 2026-09-01.

## Implications for Jengo
Any future ticket asking "let me configure X per project and have agents see it" (DoR/DoD, coding-style notes, a project-specific taboo list, etc.) should extend `MonitoredProject` + `KnownProjectContextService.BuildContextBlock`, not invent a new injection mechanism or thread a new parameter through each `Build*Prompt` method individually — the context block already reaches every prompt type in one place.

## Connections to Existing Knowledge
Related: `jengo-agi-dev-identities-cluster-design-doc-missing-1043.md` (another per-project customization gap on jengo-agi) — both point at the same underlying pattern: jengo-agi's dispatch prompts are largely global/hardcoded, and per-project variation is a recurring, underserved need.
