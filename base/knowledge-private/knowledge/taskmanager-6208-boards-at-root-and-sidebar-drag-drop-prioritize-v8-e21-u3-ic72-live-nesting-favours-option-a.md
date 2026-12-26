# TaskManager 6208: boards at the sidebar root, sidebar drag-and-drop, Project-in-Project decision (prioritize pass)

Date: 2026-10-21. Board 3. Score-first lane, no worktree, no PR. Slice 3 of the 5799 "move a project in the hierarchy" series.

## Result
Scored V8 / E21 / U3 / IC72 (all on the 1,2,3,5,8,13,21 scale, stored as sent), comment 31680, `PUT status="prioritize ready"` landed on `schedule backlog` (auto-advance, same as 6190 and 6193). The scores PUT and the comment did not move the task; only the status PUT did. The auto-advance queued handler run 312, which failed `dispatch` 503 `already_running` (attempt 1/3) because this session still held the task: harmless.

## What the estimate rests on (read these before refining)
- Slice 1 (PR #561, root folders) is still an open DRAFT, mergeable. Slice 3 stacks on it. Same files are touched by slice 2 (task 6207, access cascade), PR #670 (5798 folder rename/move needs board access) and the sidebar PRs #672 / #638. Start after #561 merges.
- A board with no Project: `ProjectBoard` has `ProjectId` (home placement), about 15 backend files read it (BoardsController, ProjectStructureController, ProjectsController, ProjectsMigration, SharesController, BoardSharing, EscalationPolicy, MyAttention, PersonWorkQuery, WhoNeedsToKnowRouter, ProjectTaskFilter, AppDbContext). Slice 1 left a deliberate 400 (`ProjectPlacement.BoardInRootFolderMessage`) for a board in a root folder. A workable model: home placement on the root scope id 0 (`Folder.RootScope`), `FolderId` = root folder or null. `ProjectsMigration` adopts boards that have NO `ProjectBoard` row into the default Project, so a root board must keep a row (ProjectId 0), not lose it. `ProjectTaskFilter.BoardIdsInProjects` filters `ProjectId IN visible projects`, so a root board never matches a Project filter: "All Tasks by Project" needs an explicit "No Project" group.
- Drag-and-drop: `AppSidebar.tsx` (about 1800 lines) has one `DndContext` with one `SortableContext` per level of a Project tree (`onTreeDragEnd` ignores a drag whose container differs from the target's). Projects and root folders are not draggable. The old `Sidebar.tsx` is the nested-DndContext trap (one DndContext per expanded folder; an item cannot be dropped into an inner context). Cross-level drops need one `DndContext` over the whole tree, droppable folder/Project rows, drop-rule checks mirroring the menu, rollback with the server's reason, and a real-browser drag. Likely two slices of 8-13.

## Project-in-Project-folder decision: live data
`GET /api/projects` (admin key, read-only) shows exactly one nested Project: Project 2 "Jengo Work" with `parentProjectId: 1, parentFolderId: 15` (folder "Internal Software" of Project 1 "a client project"). That nesting is what the owner asked for in task 5972. Option (b) and (c) both refuse it, so each needs a data fix for that one Project plus removing menu items; option (a) needs nothing. Recommendation posted: (a). It does not block scoring (one guard in `ProjectsController.Move`).

## Inferred defaults (why IC 72, below the 80 bar)
"All Tasks by Project" shows a root board in its own "No Project" group (listed when no Project filter is set); who sees a root board = whoever has board access, a root folder by name only to people who reach something in it.

Related: taskmanager-6190-project-top-level-container-gap-analysis-placement-only-config-on-board-prioritize-v55-e21-u8-ic70.md, taskmanager-6193-swimlane-state-api-cannot-express-explicit-expanded-no-timestamps-no-role-ui-prioritize-v5-e5-u2-ic75.md.
