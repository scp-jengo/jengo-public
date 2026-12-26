# TaskManager 6261: the two sprint screens and what each one has (develop 48ffd8af, 2026-10-22)

Prioritize pass for "Consolidate the two sprint screens into one" (meeting V14X8E, scored V8/E13/U5/IC75, landed schedule backlog). Nothing was built; this is the feature split a refinement or execution pass needs so it does not re-derive it.

## The two screens
| | Sprint overview `frontend/src/SprintsView.tsx` (887 lines) | Board Sprints tab `frontend/src/BoardSprintsView.tsx` (490 lines) |
|---|---|---|
| Route | `/board/{ref}/sprint/{ref}`, App.tsx `view === 'sprints'` (kanban boards fall back to the board) | BoardView `viewMode === 'sprints'` tab |
| Create | name, goal, timebox (none/1h/1d/1w/2w/custom). NO capacity, NO dates | `SprintFormDialog`: name, dates, capacity (optional, no default) |
| Assign | "Add tasks" picker over plan-backlog tasks (`planningBacklogLaneIds`), epics grouped; row = title + Assign button, NO scores | "Refined" checklist + `PlanSprintDialog` (Refined or Quotation Approval -> Planned); row = title + effort only |
| Run | start (confirm), end (no carry-over target), retrospective for closed sprints, task detail panel, ping (PR 565 draft) | start (confirm), close with carry-to-next dialog, capacity bar, completion bar `.sprint-progress`, reorder, delete, `SprintInspector` ledger chips, closed list |

the owner's walk-through (18:46-18:51): the "create sprint, set timebox 1 day, assign tasks, no scores" screen is the sprint overview; the "future sprint, edit name/capacity, inspect" and "nice bar" screen is the board tab. He wants the union, scores in the picker, capacity default around 100.

## Facts for the executor
- Picker data is `api.items(board.id)` (WorkItem already has value/effort/urgency; the priority score is value x urgency / effort^2), so scores in the picker need no backend change.
- Capacity is `Sprint.Capacity int?` (SprintsController Create/Update accept it; ValidateFields 0..1,000,000; null = not tracked). A "default 100" is therefore a frontend prefill or a deliberate new server default, not an existing setting.
- Open PRs on SprintsView: #551 (grouped list + collapsed history, mergeable CONFLICTING), #568 (full-screen detail, draft, CONFLICTING). #565 (ping) and #603 (velocity chart) are drafts, also CONFLICTING. Plan the consolidation after or on top of #551.
- Sibling 6263 (dual progress bars) says it renders one shared component on both screens and that 6261 "inherits it for free", so ordering 6261 first avoids touching both.
- `search_tasks` keyword filters one page only; the board title scan was done through `GET /api/v2/list/3/task?include_closed=true&page=0..N` (680 tasks, 25 sprint-titled).

## Open decisions left in the comment (not blocking scoring)
Which screen survives (recommended: sprint overview, it is route-based/deep-linkable); capacity default as prefill vs server default; whether dates, reorder, delete and the carry-over inspector belong to the "union".
