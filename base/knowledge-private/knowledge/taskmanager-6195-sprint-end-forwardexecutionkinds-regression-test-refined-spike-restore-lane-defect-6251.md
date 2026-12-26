# TaskManager 6195: regression test for the 5901 sprint-end whitelist - refined with a spike, found the restore-lane companion defect

Date: 2026-10-22. Board 3 (Jengo Work), refinement-backlog handler pass on a task that had been scheduled "now". Description rewritten into Definition of Ready form, task not moved, no scores written. Follow-up filed as draft task 6251.

## What the spike proved (throwaway worktree off origin/develop 48ffd8af, removed afterwards)
- A `[Theory]` over `prioritization input`, `prioritization backlog`, `next` (db teleport with `SetLane` mid-sprint, then end) passes on develop and goes red when the `ForwardExecutionKinds.Contains(...)` line is removed from `SprintLifecycleService.IsExecutionLane`. The review-lane control test stays green either way. That mutation check is the proof the test guards the fix; put it in the PR body.
- `refined` (refinement kind) cannot be a case: sprint end tries `refined -> planned` through the real gate stack and the quotation-graph policy gate refuses it ("quote before planning"), so the end answers `finished:false`, the task sits in `failed`, and the sprint stays active.
- Since the plan lock (5847) an in-sprint task can reach a pre-execution lane through the API only via a parking lane (human-input / approval / blocked), so `prioritization input` is the realistic case; the others are teleport-only and guard the whitelist itself.

## Companion defect (task 6251)
`EndAsync` writes `PreSprintLaneName = from.Name` for every task it moves back to planned, including one coming from an intake lane. `StartAsync` restores into `PreSprintLaneName` unless it is todo or a planning lane, bypassing gates. Spike: after the 5901 return, assigning the task to sprint 2 and starting it put the task back into `prioritization input` with SprintId = sprint 2. So 5901 fixed the end, not the next start. Fix options are on 6251 (restrict restore to ForwardExecutionKinds at start, recommended; or record nothing at end).

## Baseline facts worth reusing
- On develop 48ffd8af `SprintLifecycleApiTests` has 2 reds, not the 11 the sibling ticket names: `End_byFullAccessAgent_isRefusedByAgentOnlyAllowedTransitions_sprintStaysActive` and `End_byHuman_sameBoardConfig_stillReturnsTheTaskAndFinishes` both call `LaneAsync(..., "busy")` and the busy lane was removed by task 5731.
- A failing assertion line is easiest to find from the test-result lines only: the dotnet console log is full of `Failed executing DbCommand` EF noise, so grep `^\s+(Passed|Failed) TaskManager` rather than `Failed`.
- Handler outcome tool: `report_handler_outcome` with the orchestration `run-...` id answers 404 again; the only `sh-` id in the activity log belonged to the superseded run 325, run 413 (this one) had no dispatched event. Outcome went in as a comment. Same gap as the 5958 note.
- The base clone `C:\projects\taskmanager` sits on an old `main`; read code with `git show origin/develop:<path>`, never trust the working tree there.
