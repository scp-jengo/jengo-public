# TaskManager 6034 - sprint screen "is Jengo running this task?": triaged V5/E5/U3/IC68

Date: 2026-10-20. Board 3 (Jengo Work). Dispatched with the TODO template at `prioritize backlog` (transition draft ready -> prioritize backlog, fire retry). Treated as score-first triage: no worktree, PR or code.

## Outcome
- Scores PUT alone (stored unchanged, scale 1,2,3,5,8,13): value 5, effort 5, urgency 3, intent_confidence 68. Comment 30338, then `PUT status="prioritize ready"` -> landed in `schedule backlog`, no advance hold.
- Source: meeting 4OBHWB (a team member a team member, 09:19 and 09:23 UTC): the AGI should tell the team whether created tasks are running; "Pia will be running the Jengo AGI ... AGI. Mind layer" is unclear speech-to-text and was not interpreted.

## Code anchors (taskmanager develop 28aa8a2a)
- `SprintsController.Tasks` (`GET /api/boards/{b}/sprints/{s}/tasks`) returns `SprintTaskDto(... LaneKind, AssigneeName, IsHumanAttention)`; `SprintsView.tsx` ~L570-586 renders the yellow human-attention row, lane badge and assignee. A Jengo-state field follows the `IsHumanAttention` pattern.
- Lane-derived "Jengo working" already exists server-side: `BoardQueryService.IsJengoWorking(row) = Mode == Automatic && no AdvanceHoldStage`; `HumanViewController.JengoWorkingOf` feeds the NHA strip.
- Live run state: `AgentDispatchService.GetRunStatusAsync` -> jengo-agi `GET /api/tasks/{id}/runs`, exposed as `GET /api/tasks/{id}/run-status`, used by `JengoSidePanel.tsx`. Per task, so a sprint list needs a batched/cached lookup and a quiet fallback when jengo-agi is unreachable.
- Task 3436 (done) assigns Jengo on Start Jengo and unassigns on finish, so `assigneeName` already hints at it for manual starts.

## Decisions
- Recommended: lane-based state first (working / waiting on human or approval hold / idle), live-run overlay as a second slice. Live "running" from handler runs is unreliable until the correlation-id bug (JengoWork 5958) ships: runs stay `dispatched`.
- Build inside/after the sprint-screen redesign cluster (6017, 5986, 6035, 6033); they share the row component.
- No duplicate on the board (title scan of ~400 tasks, include_closed).

## Gotcha found
A comment POSTed with `--data-binary @file` where the JSON uses the `—` escape for an em-dash was stored mojibaked (`\xe2€”`). So the file-based workaround does NOT protect comment bodies either, and a JSON unicode escape does not help: the server mangles the character. Use ASCII punctuation in comment text, including task-title link labels (write the label with `-`, or skip links to titles that contain an em-dash). Comments cannot be deleted (DELETE 405), so a one-link cosmetic glitch was left as is rather than adding a noise comment.
