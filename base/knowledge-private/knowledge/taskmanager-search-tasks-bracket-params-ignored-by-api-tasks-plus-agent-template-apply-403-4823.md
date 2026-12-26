# TaskManager: MCP `search_tasks` array filters are silently ignored; agents cannot re-template a board (task 4823)

Found while refining JengoWork task 4823 (Projects phase 3: API/MCP parity, All Tasks Project filter, private board setup).

## 1. `GET /api/tasks` does not bind bracketed array params (live-confirmed 2026-10-03)

`TasksController.List` binds plain comma strings: `boardIds`, `laneNames`, `itemIds`. The MCP tool
`search_tasks` (`mcp-server/index.js`) sends `boardIds[]`, `statuses[]` and `itemIds[]` (ClickUp-v2 style,
which is only correct for `ClickUpV2Controller`, where `[FromQuery(Name = "statuses[]")]` exists).

Live check against tasks.a client project.com with a normal key:

| query | total |
|---|---|
| (none) | 4641 |
| `boardIds=84` | 0 (works) |
| `boardIds[]=84` | 4641 (ignored) |
| `laneNames=review` | 51 (works) |
| `statuses[]=review` | 4641 (ignored; the native endpoint has no `statuses` param at all) |

So the board, status and id filters of `search_tasks` have been no-ops. Same bug class as task 4085's `list_tasks`
`status=` vs `statuses[]` fix: a tool/endpoint pair whose param NAMES and SHAPES were never round-trip tested.
`docs/mcp-parity.md` row 15 still lists cross-board search as "missing" although the tool exists.

**How to apply:** when adding any filter to `search_tasks` (e.g. the Project filter of 4823), send comma-joined
`projectIds=1,2` and add a test that asserts the total CHANGES versus the unfiltered call. A tool test that only
checks "200 and some items" passes on an ignored filter.

## 2. Agents cannot apply a swimlane template to an existing board

`SwimlaneTemplatesController.Apply` returns 403 for non-`MayOverrideDataGates` actors when the template would remove
refinement/scheduling-graph lanes (tasks 4677/4676), and for any agent user when it would remove the deployment lane
(task 4767). A board created with the 15-lane default therefore cannot be re-templated by an agent session;
an admin human (the owner) must click Apply, or the change has to ship as an admin-run path. Spec such tickets with the
human step explicit instead of discovering the 403 at implementation time.

## 3. Lane-name matching in guardrail seeding

`DefaultBoardFactory.SeedExecutionGuardrailsAsync` matches lanes by NAME (`done`, `obsolete`, ...). A custom
template with a lane literally called "Done" receives the agent-only `human_only` policy. Harmless for humans, but a
custom-board test should assert there are no score-gate policy rows left for the board after the template apply.

## 4. Why the All Tasks "duplicate" worry is mostly structural

A work item belongs to exactly one board (`WorkItem.BoardId`) and All Tasks filters by board id. Duplicates can only
come from a JOIN on project placements or from summing per-board counts per Project. Implement the Project filter as
"board id IN (distinct board ids of the selected Projects)" and test a board placed in two selected Projects.

Related: [[taskmanager-projects-root-entity-4821-no-project-entity-admin-override-defeats-private-board]].
