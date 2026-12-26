# Sprint handling: "N of M agents done" counted finished runs, not lane moves (task 6220)

**Date:** 2026-10-21 | **Board:** JengoWork board 1 (Jengo AGI) | **Source:** meeting 0XWLF7 (the owner + a team member)

## Observation
The "Handle active sprint 25 (board 3)" run showed "13 of 16 agents done" while the sprint's tasks were still mostly in `execute backlog`. Live check of sprint 25 (sprint id 35, `GET /api/boards/3/sprints/35/tasks`): 18 tasks, 7 execute backlog, 8 review backlog, 1 accept obsolete, 3 done.

## Evidence that a finished run is not a lane move
- Task 5906 (PR 562) and task 5993 (PR 569): the execute run posted a "Started: draft PR ..." comment and then `unassigned` Jengo, with no `moved` activity row. Both stayed in `execute backlog`. Activity: `GET /api/items/{id}/activity` (newest first).
- Task 5954 left execute backlog for review backlog only through a manual move by the owner's ChatGPT connector, not by a handler agent.
- On board 3 an implementing agent finishes execute by moving to `execute ready` (see knowledge on task 5972); an agent that stops after the PR comment looks finished to any run-level counter.

## Where the counter is NOT
`git grep` on origin/develop of `<github-org>/jengo-agi` and `<github-org>/taskmanager` finds neither "agents done" nor "Handle active sprint" outside AGENT_PROGRESS notes. The emitter is most likely a Workflow-tool run (its progress counts finished sub-agent calls) started from an interactive session, so the fix target is that workflow script or its prompt, not the dispatcher.

## Reuse
- For any "N of M done" claim about agents, verify against the artifact the agent was supposed to change (the lane), never against the run lifecycle.
- A refinement dispatch can run `GET /api/boards/{b}/sprints/{s}/tasks` (fields: laneName, swimlaneId, laneKind, outcome) plus `/api/items/{id}/activity` to compare claim and reality in two calls.
- `skills/clickup-refinement.md` is ~700 KB with very long lines: the Read tool refuses it even with offsets. Use `sed -n 'A,Bp' file | cut -c1-700` from Bash to read the procedure.
