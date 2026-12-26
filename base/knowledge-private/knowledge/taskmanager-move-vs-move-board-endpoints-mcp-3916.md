---
name: taskmanager-move-vs-move-board-endpoints-mcp-3916
description: TaskManager's WorkItemsController has two similarly-named move endpoints with incompatible bodies; confusing them 400s with a misleading message, and a prior session's "live tested, all tools work" claim did not catch it
metadata:
  type: project
---

TaskManager (`<github-org>/taskmanager`) exposes two different endpoints for moving a task, and
they are NOT interchangeable:

- `POST /api/items/{id}/move` — same-board swimlane reorder (drag-drop). Body:
  `MoveItem(int SwimlaneId, double Position, bool Override = false)`.
- `POST /api/items/{id}/move-board` — re-homes a task onto a **different board**'s first
  swimlane. Body: `MoveBoardRequest(int BoardId, bool Override = false)`.

Sending a cross-board move to `/move` with an unrecognized field (e.g. `targetListId`) does
not throw a binding error — `SwimlaneId` silently defaults to `0`, and the endpoint returns a
plain 400 `"Swimlane does not belong to this board"`. That message reads like a caller mistake
(wrong board ID), not "you hit the wrong endpoint" — easy to misdiagnose.

**Why: task 3916 (MCP server for TaskManager)** shipped a `move_task` MCP tool calling
`/move` with `{ targetListId }`. The task's own comment history had a prior-round claim
("MCP server gebouwd en live getest. Alle 7 tools werken") stating all 7 tools were live-tested
— but `move_task` was in fact broken the entire time; nothing in that round's comment showed
evidence of actually exercising a cross-board move. The bug only surfaced when this session
wrote `mcp-server/verify.mjs` (the ticket's own "machine-checkable" test ask: a Node script
calling all 7 tools against a real key) and actually ran a cross-board move end-to-end, then
re-fetched the task to confirm the board id changed.

**How to apply:** when reviewing or re-verifying any TaskManager automation/integration that
moves tasks, check whether it targets `/move` (same-board only) or `/move-board`
(cross-board) — the two are easy to conflate given the endpoint names and the task's own
history can claim "verified" without having actually exercised the failing path. More
generally: a prior session's "tested, works" comment on a mutate-style tool/endpoint is not a
substitute for independently re-running that exact action live, especially for anything with
more than one similarly-shaped API to choose from. See [[jengo-knowledge-private/knowledge/merged-pr-grep-verification-misses-wrong-test-assertions.md|merged-pr-grep-verification-misses-wrong-test-assertions]] for the same principle applied to test assertions instead of endpoint choice.
