---
title: Sidebar drag-and-drop - every Project's BoardTree owns its own dnd-kit DndContext, so a Project row cannot be dropped on a folder row with dnd-kit
source: JengoWork task 6028 (refinement-backlog handler run 167, 2026-10-20)
type: discovery
date_integrated: 2026-10-20
tags: [taskmanager, jengowork, sidebar, dnd-kit, drag-and-drop, projects, refinement]
relevance_to_jengo: any ticket that asks for drag between two parts of the sidebar tree (Project onto folder, Board onto Project) hits this before it hits anything else
---

# Cross-tree drag in the TaskManager sidebar needs a different mechanism than the reorder drag

## What the code does (frontend/src/AppSidebar.tsx on develop 28aa8a2a)
- `BoardTree` (one per Project) renders its own `<DndContext>` with one `SortableContext` per level (project root, each open folder). Items are keyed `f{id}` / `b{id}`; `onTreeDragEnd` only reorders siblings of the same kind in the same level, and `sameLevelClosestCenter` filters every other candidate out. Moving a board into another folder stays in its "..." menu.
- `ProjectsTree` renders the Project rows around those `BoardTree`s. Project rows are plain `SidebarMenuButton`s, no `useSortable`, and the nested Project rows are drawn inside the parent's `BoardTree`.
- The move itself already exists end to end: `confirmMove` -> `api.moveProject` -> `PUT /api/projects/{id}/move` (task 5972, PR #549), with optimistic placement (`pendingMoves`), reveal of the target, rollback and a "move failed" line. `moveTargets` / `folderRows` in `projectNesting.ts` give the valid targets.

## The trap
A droppable registers with the NEAREST `DndContext`. A dnd-kit draggable placed outside a Project's `BoardTree` can therefore never land on a folder row inside it. The obvious "add `useDraggable` to the Project row" plan silently stops at Project-on-Project drops.

## Options (as written into task 6028's spec)
1. Native HTML5 drag events on the Project row (`draggable`, `onDragStart`) and on the targets (`onDragOver`, `onDrop`), calling `confirmMove`. No dnd-kit nesting issue, reorder drag untouched; no touch or keyboard drag, so the "..." menu stays that path. Effort 3.
2. Hoist one `DndContext` above the whole tree. Touch and keyboard drag come for free, but `onTreeDragEnd` and the per-level state have to be rebuilt around it. Effort 5.

## Reuse
The same limit applies to "drag a Board onto a Project" (task 5975's drag half). Take the target set from `moveTargets`/`folderRows`, not a new rule, so the extra target kinds sibling work adds (root folders, draft PR #561 for task 5799) land in one place. Tests for the reorder drag drive dnd-kit's keyboard sensor (`keyboardMove` in AppSidebar.test.tsx); HTML5 drag tests use `fireEvent.dragStart/dragOver/drop` with a stub `dataTransfer`.

## Handler-session notes from the same run
- Refinement backlog lane map on board 3: backlog 1630 -> input 32 / approval 1763 / ready 33 / accept obsolete 1576. The handler asks for 33; the outcome endpoint still 404s for the `run-` id (task 5958 open), so the outcome goes in a comment and the task is not moved.
- A schedule-phase run for the same task was superseded because a human (the owner) moved the task to `schedule ready` himself; read `GET /api/items/{id}/handler-runs` `statusDetail` as the answer to "is the idea wanted?" before re-asking a question a human already answered with a move.
- Writing the task description with a plain PUT (description only, ASCII) left status and all scores untouched on this task, even with value, effort and intent_confidence already set.

## Cross-connections
- jengowork-handler-run-correlation-id-never-reaches-session-statehandler-envelope-mismatch-5958.md
