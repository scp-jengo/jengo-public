# TaskManager 6221: move Jengo Work + Jengo Work Epics boards into project "Jengo Work" (prioritize-lane triage, 2026-10-21)

Dispatch: `(created) -> prioritize backlog` under the TODO template, correlation `created-6221-8238022f`. `handler-runs` = `[]`, activity showed only created/assigned, comments empty (re-fetched twice). Treated as score-first triage: no worktree, no PR, no board mutation.

## Facts read-only
- Boards 3 "Jengo Work (Task Manager)" and 96 "Jengo Work Epics" (type `epics`) both have home folder 17 "JengoWork" (parent folder 15 "Internal Software" of project 1 a client project). Folder 17 holds only those two boards.
- Project 2 "Jengo Work" (parent_project_id 1, parent_folder_id 15) has no boards and no folders (`list_project_boards(2)`, `list_project_folders(2)`).
- Intent from transcript 0XWLF7 (16:14:29 and 16:14:45): both boards belong in the project, not a folder; operational owner the owner, a team member added as contributor.
- Task 5975 comment 30108: the owner moved the Task Manager board into the project via MCP on 2026-10-20 ("confirmed working"), yet the project was empty a day later. Unknown whether it was reverted or never stuck. A linked placement (`place_board`) would show in `list_project_boards`, so it is not just a link that is hidden.
- MCP tools: `move_board_in_project` (moves the HOME, like dragging in the sidebar), `place_board` (linked placement, needs owner/admin of target project plus 'full' on board), `unplace_board`. Folder tools: create/rename/move only, no delete, so "old folder cleaned up" probably leaves an empty folder 17.

## Scored
V5 / E3 / U5 / IC80 (stored as sent). Order used: PUT four scores with no status (status stayed `prioritize backlog`), comment 31783, then `status: prioritize ready` which echoed `schedule backlog`.

## Why IC 80 and not higher
The goal is unambiguous; the means is two MCP calls. The unknowns are the unexplained 20 Oct move and the folder cleanup. Did not try the move from this lane: Execute needs a human release for agents, and the move changes the sidebar for everyone.

## Reuse
For "data move" tickets, check the MCP tool list before scoring: effort is minutes when a tool exists. When a sibling ticket claims a workaround worked, verify the end state (`list_project_boards`) instead of trusting the comment.
