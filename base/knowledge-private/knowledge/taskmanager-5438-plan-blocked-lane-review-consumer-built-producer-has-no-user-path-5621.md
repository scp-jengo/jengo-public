---
title: Reviewing "shows linked X / suggests when X resolves": check who can CREATE X from a user surface (task 5438, plan blocked lane)
source: JengoWork task 5438 REVIEW dispatch (TaskManager board 3), PR #367 already merged (423ac05)
type: verification-technique
date_integrated: 2026-10-15
tags: [taskmanager, review, plan-blocked, dependencies, producer-consumer, scratch-instance, develop-red]
relevance_to_jengo: a fully tested consumer can sit on top of a data link nobody can create without a raw API call; reads as complete in a diff-only review
---

# What happened

Task 5438 added the Plan phase `plan blocked` lane (Ready kind + new `blocked` lane type + Plan stage). Its
fix round (merged in PR #367, shared with 5415/5448/4599) shows, per blocked task: the reason the mover wrote, the
linked blocker tasks (existing `WorkItemDependency` edges), the human owner, and a "move back to planned" cue once
every linked blocker is finished. `PlanBlock.cs` is the single place that answers all of it; gates, sprint picker and
panel all call it.

# Independent verification that worked (re-usable recipe)

- Detached worktree of `origin/develop`, `dotnet build --no-incremental`, then `--filter PlanBlocked` -> 26/26.
- Frontend: root `tsconfig.json` is references-only, so `npx tsc -p tsconfig.app.json --noEmit` (bare `tsc --noEmit` is a silent no-op).
- Real browser: the PR's own `scripts/verify-5438-plan-blocked.py` against a scratch instance of the build:
  `npm run build` (outputs into `TaskManager.Api/wwwroot`), then start the API with
  `ConnectionStrings__Default=Data Source=C:\temp\...db`, `ASPNETCORE_ENVIRONMENT=Development`,
  `ASPNETCORE_URLS=http://<ip-address>:<free>`, and **`JengoAgi__BaseUrl=''` + `JengoAgi__ApiKey=''`** so a scratch
  TaskManager cannot call back into the live jengo-agi on :8199. Kill by the listening PID (Get-NetTCPConnection), not the `dotnet run` parent.
- Red develop: 103 of 2609 API tests failed; the TRX (`--logger "trx;LogFileName=C:/...trx"`) grouped by class and
  grepped for "plan blocked" in message+stack gave 0 hits -> not this lane. `-v q` alone never prints failed test names.

# The finding (producer vs consumer)

The linked-blocker half of the feature has no user-reachable producer: dependency edges are created only by
`POST /api/items/{id}/dependencies` (HierarchyController, task 4011). No task-panel UI, no ClickUp-v2 field, and
`mcp-server/epic-tools.js` lists task dependencies as unsupported. So in practice the lane shows the free-text reason,
and the "blocker finished" suggestion fires only for an API-made link. Code and tests were correct; a diff-only
review cannot see this because the missing piece is a file the PR never touched.

Review check to add to the list: for every "shows linked X" / "when X resolves, suggest Y" feature, grep the
frontend, MCP server and v2 controller for the CREATE path of X; zero hits = the consumer is built but unreachable
for people. Proportionality: not a merge blocker when the consumer is complete and the producer is a pre-existing
separate capability - approve, file a follow-up (here #5621), name it in the verdict. Mirror image of
"backend flag unconsumed by frontend" (consumer missing) in the review protocol.

# Open (not code)

Live board 3 has the `ready` lane but no `plan blocked` lane: applying template v2.3 is still the human admin step.
`GET /api/boards/3/swimlanes` is the cheap read-only check.
