---
title: TaskManager All Tasks role→lane filter is an invisible hard override, not a default
source: JengoWork task 50 refinement (2026-08-09)
type: discovery
date_integrated: 2026-08-09
tags: [taskmanager, jengowork, roles, swimlanes, filters, refinement]
relevance_to_jengo: Prevents mis-speccing/mis-implementing the next TaskManager filter ticket by carrying forward the exact current behavior instead of re-deriving it from a vague ticket description.
---

# TaskManager All Tasks role→lane filter is an invisible hard override, not a default

## Core Claims

1. `frontend/src/TasksView.tsx:29-34` already computes `effectiveFilters.laneNames` from the active role's `visibleLanes` entries marked `'full'`, and this **always overrides** whatever the user has manually filtered — it is not a starting point the user can override, it's a permanent restriction with zero UI indication that it's happening.
2. Swimlanes are per-board custom entities (`Swimlane.BoardId`, `TaskManager.Api/Models/Entities.cs:55-72`), but the Role feature already treats them as a **global equivalence class by name**, not by per-board ID: `RolesController.LaneNames()` returns `_db.Swimlanes.Select(Name).Distinct()` across every board, and `TasksController.List` matches on `laneNames` (comma-separated, name-based) rather than a numeric swimlane ID (`TasksController.cs:53-68`).
3. "Role" in this codebase has no server-side per-user identity mapping. It's a shared, board-independent `Role` entity (`Entities.cs:103-112`) picked manually from a header dropdown and persisted in `localStorage['taskmanager.role']` (`App.tsx:17,35-38,46-49`) — "your role" always means "whichever role this browser last selected," not anything tied to the logged-in user server-side.
4. The All Tasks screen's project/swimlane filters are currently **single-select dropdowns** (`TasksView.tsx:80-96`), and the backend (`TasksController.List`, `TasksController.cs:57-58`) only accepts one `boardId` at a time — no multi-board filter exists yet.

## Key Concepts

- **Lane name as cross-board key**: the codebase already has a working pattern for treating same-named swimlanes on different boards as "the same lane" for role-visibility purposes. Any future ticket needing to group/filter/aggregate swimlanes across boards should reuse this name-matching convention rather than inventing a new one.
- **Invisible hard override vs. editable default**: these are different behaviors and easy to conflate. The former can't be seen or changed by the user; the latter is a starting UI state the user can then adjust. A ticket asking for "X based on your role" needs this distinguished explicitly, since the codebase already has an instance of the former that a naive read could mistake for satisfying a request for the latter.

## Implications for Jengo

When refining or implementing any TaskManager ticket that touches roles, swimlanes, or the All Tasks filters, check `TasksView.tsx`'s `effectiveFilters` memo first — it's a common gotcha spot where a new feature could accidentally either (a) leave the old hard override in place underneath a new visible control, producing confusing double-filtering, or (b) remove the override without users noticing prior board-wide behavior changed.

## Connections to Existing Knowledge

- [[taskmanager-boards-have-zero-access-control-model]] — related "invisible restriction" class of gap in the same app (board access), same repo.
- [[taskmanager-fullscreen-task-editor-lane-scoped-not-batch]] — another lane-scoping nuance in this repo worth cross-checking on lane-adjacent tickets.

## Actionable Takeaways

- Future TaskManager tickets involving swimlanes: default to name-based matching (`laneNames` pattern), not per-board `swimlaneId`, when the ask spans multiple boards.
- Future TaskManager tickets involving "your role": clarify whether it means the existing client-side active-role selector, or a genuinely new server-side per-user default — don't assume either without checking the ticket's intent.
