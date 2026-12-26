---
title: TaskManager board creation never uses its own SwimlaneTemplate feature
source: JengoWork task 3685 refinement session (board 3, TaskManager)
type: discovery
date_integrated: 2026-09-18
tags: [taskmanager, swimlanes, board-creation, structural-gap]
relevance_to_jengo: any future TaskManager task touching board creation, swimlane defaults, or the SwimlaneTemplates feature
---

# TaskManager board creation never uses its own SwimlaneTemplate feature

## Core Claims
1. `SwimlaneTemplate`/`SwimlaneTemplateLane` are real DB entities with full CRUD+apply (`TaskManager.Api\Controllers\SwimlaneTemplatesController.cs`), shipped by an earlier task (see [[taskmanager-swimlane-templates-359-refined]]) — but no template is seeded by default and none is wired into board creation.
2. Every board created through the normal web UI (`BoardsController.Create`, `TaskManager.Api\Controllers\BoardsController.cs:97-153`) gets a fixed 15-lane "Code Project" layout hardcoded inline in C#, not sourced from the `SwimlaneTemplate` table at all.
3. There is no template picker anywhere in board creation — the frontend flow is a bare `window.prompt('New board name')` (`frontend\src\Sidebar.tsx:80-86,164,236`), no modal component exists.
4. A SEPARATE code path, `TaskManager.Import\PlanApplier.cs:30-78` (a CLI import tool, not the web UI), creates boards with **zero** hardcoded lanes — lanes there come purely from the imported ClickUp list's own statuses. This is the one board-creation path that genuinely omits the Code Project layout.

## Key Concepts
- **SwimlaneTemplate feature**: user-saved, named, portable lane configurations (save current board's lanes as a template, apply a template to a board later). Exists, works, but is an isolated feature never consulted at board-creation time.
- **"Code Project" layout**: the specific 15-lane set (backlog → archive) used across most JengoWork boards; currently exists only as inline code, not as data.

## Implications for Jengo
- A ticket saying "new boards don't get the code project swimlanes" is only literally true for the CLI import path, not for boards created via the normal UI (which always gets that exact layout, just not as a selectable template). Any future report shaped like this should be checked against BOTH creation paths before diagnosing.
- The natural fix (seed the hardcoded layout as a real template, add a picker defaulting to it) satisfies both "always get it by default" and "let me choose a different one" in a single design — no need to treat this as an either/or requiring a human decision.

## Connections to Existing Knowledge
- [[taskmanager-swimlane-templates-359-refined]] — where the SwimlaneTemplate feature itself was built.
- [[taskmanager-swimlane-dropdown-358-shipped]] — sibling swimlane feature (per-task lane dropdown), unrelated to board creation.

## Actionable Takeaways
- Before diagnosing any future "board X doesn't have the right swimlanes" report on this repo, check which creation path produced the board (web UI vs. `PlanApplier.cs` import) before assuming it's a bug in `BoardsController.Create`.
- Task 3685 (this session) refined a spec to extract the hardcoded layout into a seeded template and add a creation-time picker, reusing the existing `SwimlaneTemplatesController` apply logic.
