# TaskManager 6028 - "move a project into a folder via drag or UI": duplicate of 5972 / 5975, drag-only slice left (2026-10-20)

Dispatch: `(created) -> prioritize backlog` under the TODO template (meeting A8NAKO, created by the connector). Score-first triage, no worktree/PR.

## Finding
- The board title scan (`GET /api/v2/list/3/task?include_closed=true&page=0..2`, regex `folder|nest|sidebar|move.*project|drag`) found five siblings from the same remark: 5972 (menu path, PR #549 merged into develop 28aa8a2a, in testing), 5975 (board into project, soon), 5799 (full hierarchy rules, plan backlog), 5977 (indentation, soon), 6027 (indentation duplicate).
- The only part not covered is "via drag": on develop `AppSidebar.tsx` wraps only folders (`f<id>`) and boards (`b<id>`) in `SortableTreeItem` (dnd-kit, reorder only); project rows are not draggable and no drop target accepts a project. Menu path exists via `MoveProjectDialog`, `api.moveProject`, `PUT /api/projects/{id}/move`.
- The transcript (A8NAKO 07:19) says "I can move it to a folder, but not to a project" - said on a build before #549 was deployed.

## Decision
V3/E3/U2/IC60 (values from the 1,2,3,5,8,13 scale), comment 30247 led with the one-line ask (close as duplicate or confirm drag), PUT `prioritize input` first, then scores, then `assignees.add [1]`. Agents cannot mark obsolete, so the duplicate verdict is a human call. If the owner confirms drag, it becomes a drag-only slice: draggable project row + folder/project drop targets + client cycle check, reusing the move endpoint.

## Reuse
Same recipe as 6017/6019/6022/6027: title scan first, read the live code for the residual slice, then park with a close-as-duplicate ask instead of scheduling a second copy.
