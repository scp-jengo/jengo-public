# TaskManager task 6007: the task-detail move UI is three unlabeled rows (triage, 2026-10-20)

Task 6007 (board 3, A8NAKO meeting 08:06-08:07): the owner could not find "review" when moving a task out of `execute input` and read "Prioritize review backlog" off the screen. Handled as a score-first triage (no code): V5 / E5 / U3 / IC60, comment 30302, `PUT` with scores + `status: prioritize ready` echoed the scores and hopped to `schedule backlog`.

## How the move UI is built (origin/develop, 2026-10-20)

1. `Move to:` row (`TaskDetailPanel.tsx`, `.quick-transitions`): one button per entry of `detail.transitions`, built server-side in `TasksController.Detail` from `Swimlane.DefaultTransitionsJson`. It renders `transition.name` only. `transition.label` (from `TransitionLabelsJson`, e.g. "input given" on execute input -> execute backlog) is sent but never shown.
2. Workflow action zones (`WorkflowActionZones.tsx`): STAGE buttons (Prioritize, Refine, Quote, Execute, Obsolete, Needs input, Back to Draft) from `GET /api/items/{id}/actions`. `validDestinations` (task 5428) hides non-actionable ones. There is no Review stage, so review is not a button at all.
3. `Force move` (`ForceMoveDialog.tsx`): flat `<select>` of every lane name on the board, no phase grouping.

Live check (task 4972 in `execute input`): default transitions = one entry (`execute backlog`); actions: Execute available, Obsolete available, the rest blocked. So from an input lane review is reachable only through Force move.

## Gotchas for whoever builds the fix

- The stage buttons and the lane buttons sit in adjacent rows with no headings; a stage label followed by a lane name reads as one phrase. The exact string "Prioritize review backlog" was not reproduced from code.
- Group Force move by `lane.phaseName` and show `label` where a lane config has one: frontend only. Making review a first-class destination from `execute input` / other input lanes is board-3 transition config (server).
- The mis-move into `execute input` that started this is a different bug (stale fire retry, `Automatic fire retry replays a stale fire...`).
- Predecessor: task 5428 (done) already hid invalid stages; do not redo it, extend it.

Related: task 6012 (backward moves need a comment), 6022/6023/6032 (approve button visibility), 5994 (buttons fire without state check).
