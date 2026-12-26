# TaskManager 5955: execute dispatch on a card the human already moved - verify the PR against live data, check what a global startup migration would touch

**Date:** 2026-10-21 - **Task:** JengoWork 5955 (board 3, phase-model follow-through) - **Dispatch:** execute backlog -> review backlog, "automatic fire retry"

## What happened

- The checklist was finished live on 19-10 through REST (transitions wired on all lanes, archive #45 and busy #38 deleted, `deployment` -> `deploy backlog`). Only "check that the Workflow Editor renders it" was open; a team member approved the EUR 40 quote, the owner moved plan -> execute (10:48), opened PR #637 (11:02) and moved execute -> review backlog himself (11:03, ChatGPT connector key, implementation_confidence 85). The execute dispatch arrived at 11:11 on a card already in review backlog.
- Per the standing pattern (see 6038, 6081): no status move, no score write. Instead do the genuinely open work and post one evidence comment.

## What was verified (and how)

1. **Editor render** - python Playwright, `extra_http_headers={"Authorization": <taskmanager key>}`, board page -> `[data-testid=open-board-settings]` -> `[data-testid=open-workflow-editor]`. Compared every `.wf-phase-card` (name, phase-type select, `.wf-lane-row` data-lane-type + name) with `GET /api/boards/3/workflow`. A `ctx.route` guard aborts any non-GET to `/workflow` or `template` URLs so a stray click can never save. Result: 12 phases / 41 lanes identical.
2. **Editor finding** - the Deploy phase has `deployTarget: null`, the editor shows "A deploy phase needs a deploy target environment" and disables Save; the server refuses the same save (`deploy_missing_target`). Board 3 is the only one of 86 boards with a deploy phase (loop `GET /api/boards/{id}/workflow` over `GET /api/boards`). Side facts: the editor sorts lanes by type, not board order, and the document has no transition fields.
3. **PR #637 blast radius without a DB copy** - TaskManager is not deployed on this host, so there is no SQLite file to copy. `GET /api/boards/{id}/swimlanes` exposes `laneKind`, `laneType`, `phaseName`, `defaultTransitions`, so the PR's three startup queries were emulated in Python across all 86 boards (1635 lanes). Result: wiring and dangling-id cleanup change nothing; the `LaneKind == deployment && Name == "deployment"` rename hits 8 OTHER boards (12, 67, 92-95, 97, 98), bypassing the rename guards, while Jengo AGI's `DeploymentPolicy.AllowedTaskStatuses` defaults to `testing`/`deployment`.
4. Build of the PR branch in a detached throwaway worktree: 0 errors; `BoardWorkflowApiTests|BoardWorkflowTests|WorkflowFoundationApiTests` 68/68 (the startup block runs in every WebApplicationFactory host). The PR has no CI at all (`statusCheckRollup` empty), so building it yourself is not optional.

## Reusable lessons

- A "wire/rename/clean" startup migration written for one board is global by default: it keys on lane kind/name, not on board 3. Always emulate its WHERE clauses over `GET /api/boards` + `/swimlanes` before judging it; the API exposes enough columns.
- A task whose checklist was done by hand via REST needs no code PR; the PR body will be stale (it listed the already-deleted lanes as open).
- "Idempotent" is not "once": a migration that re-wires every lane with an empty transition list on each restart overrides lanes a human emptied on purpose.
- Detached verify worktrees: `git worktree add --detach <path> FETCH_HEAD`, build + targeted tests, `git worktree remove --force`, then confirm the directory is gone.

Related: taskmanager-6038 execute dispatch (human outran the agent), taskmanager-5972 (board 3 finish move = execute ready), taskmanager-1526 (Playwright header auth technique).
