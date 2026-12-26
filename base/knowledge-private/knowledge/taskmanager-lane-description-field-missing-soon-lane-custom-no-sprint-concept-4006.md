# TaskManager lanes: no human-facing description field, `soon` is a hand-added lane, no sprint concept (task 4006)

## Core Claims
- `Swimlane` (TaskManager.Api/Models/Entities.cs) has exactly one free-text field, `AutomationInstructions`. It is agent-facing ("how automated tasks in this lane are handled"), internal-only on customer boards (task 3595), and the frontend never renders it in the lane header. There is NO human-facing lane description; a "tooltip per lane" ticket needs a new column, not a reuse of `AutomationInstructions`.
- `DefaultBoardFactory.DefaultLanes` seeds `someday` and `planned` (lane kind `ready`) but NOT `soon`. The live `soon` lane exists only on boards 2 and 3, was added by hand, and has lane kind `none`, so it is not priority-sorted and shares none of the `ready` gates. Check `GET /api/boards/{id}/swimlanes` per board before assuming a lane name is universal.
- TaskManager has no Sprint / Iteration / Milestone entity and `WorkItem` has no sprint field (only optional `DueDateUtc`). A ticket that says "only enter planned if linked to a sprint" presupposes a concept that does not exist.
- Per-lane task COUNT already renders (`items.length`, plus `/wipLimit`); per-lane total EFFORT does not. `WorkItem.effort` is already on every loaded task, so a lane effort sum is client-side only, no endpoint.

## Mechanism (how a new lane field must be threaded)
Schema is `EnsureCreated()` plus startup `TryExec("ALTER TABLE Swimlanes ADD COLUMN ...")` self-heal in Program.cs. A new lane column has to be carried through: BoardsController lane DTOs (create/update), `DefaultBoardFactory.LaneSpec`, `SwimlaneTemplateLane` entity + `TemplateLaneDto` + `SwimlaneTemplateApplier` (matched-lane refresh AND new-lane create branches) + create-from-board in SwimlaneTemplatesController, and the Program.cs template seed/CREATE TABLE.

## Implications for Jengo
- Refining a lane/board-config ticket: grep `AutomationInstructions` first, then decide whether the ticket wants a new human-facing field; do not silently alias the two.
- When the ticket's optional third ask needs a missing concept, split it into a `needs input` decision task with A/B/C + recommendation (done here: 4029) and refine the buildable part; do not park the whole ticket.
- API path trap: the lane list is `/api/boards/{id}/swimlanes`; `/api/swimlanes/{id}` returns a non-JSON body.
- Base clone `C:\projects\taskmanager` sits on `main`, 62 commits behind, with stray untracked `44_refined-body.json` files from earlier sessions: read via `git show origin/develop:<path>` (with `MSYS_NO_PATHCONV=1`), never the working tree.

## Connections to Existing Knowledge
- Partial-false-premise disposition: `refinement-partial-false-premise-vs-total-fabrication-disposition.md`
- Decision proposal instead of bare needs-input: `refinement-decision-proposal-not-bare-diagnosis-1573.md`
- Lane kinds / verify gate: taskmanager `docs/verify-gate-design.md`
