---
title: TaskManager start_jengo (task 4127) - complementing an interactive bulk session instead of competing; the JS-only PR left the audit Done-when unmet
source: JengoWork task 4127 (board 3), PRs <github-org>/taskmanager#173 (backend half, this session) and #174 (MCP tool, interactive session jengo-interactive-fable-20260924), 2026-09-24/25
type: pattern
date_integrated: 2026-09-25
tags: [taskmanager, jengowork, mcp, concurrency, audit, verification-recipe, dotnet-tests]
relevance_to_jengo: third same-day dispatch onto a task the owner's interactive bulk session had already claimed; this time the sibling's PR did not exist yet when work started, so the question was what to build so that the overlap could be dropped cheaply once it appeared
---

# Task 4127: start_jengo next to a bulk-claimed sibling PR

## Core Claims
1. **On a bulk-claimed task, build the part the bulk session will NOT build first.** The bulk
   session's own parity matrix (row 30) had scoped 4127 as "no new backend surface needed", i.e.
   JS-only. The task's Done-when, however, said "run is visible in audit history" and "audit
   which key started the run and when" - and `TaskChatController.Dispatch` wrote no
   `ActivityLog` row at all (jengo-agi's later `assigned` row is attributed to jengo-agi's own
   key, not the starter). Backend audit row + done-lane guard + tests + i18n label was the
   remainder; it was committed first. When the sibling branch `task/4127-mcp-start-jengo`
   appeared (21:59Z, 46 minutes after its "AGENT WORKING" claim, 9 minutes after my Started
   comment), dropping my own JS tool was a `git checkout -- mcp-server/index.js` - no rework.
2. **Verify the sibling's tool against your own backend, and put that in both PRs.** Their
   `index.js` (from `FETCH_HEAD`) ran over stdio against my harness: start -> agent id; repeat ->
   "Rejected (503): An agent is already running this task"; done-lane task -> "Rejected (409)"
   (their 4083 `api()` error relay made my new 409 read cleanly); `get_task_activity` showed
   `dispatched ... via API key "e2e-mcp-key"`. That single run is the evidence for #173's PR body,
   the review comment on #174, and the JengoWork comment.
3. **The bulk session posts its own review + implementation_confidence; do not clobber it.** Its
   comment landed 22:00:15Z, status `review`, implementation_confidence 85 - between my
   pre-finalize check and my own comment POST. The PRE-POST RACE RE-CHECK caught it: no status
   PUT, no score PUT (85 matched my own estimate anyway), one comment stating that #173 is the
   complementary backend PR and why #174 alone does not meet the audit Done-when.
4. **Harness recipe for a C#-touching dispatch change** (extends the 4084/4085 recipe, which
   reused a sibling's build): copy `TaskManager.Api/bin/Debug/net10.0` to `C:\temp\<task>_run`
   before `dotnet test` can rewrite it, start it with `JengoAgi__BaseUrl` pointed at a 30-line
   Node stub (`POST /api/tasks/dispatch`: first id -> 200 `{success,agentId}`, repeat -> 503
   `{success:false, reason:"An agent is already running this task"}`, 999999 -> 404, checks
   `X-Api-Key`), seed Users+ApiKeys via `PRAGMA table_info` (fill NOT-NULL columns), then drive
   `mcp-server/smoke-stdio.mjs` with a calls JSON. Stop by PID file, never by image name.
5. **Two small gotchas.** (a) `board.Lanes.Single(l => l.LaneKind == "done")` throws: the
   default template has more than one done-kind lane (done + obsolete-style lanes share the
   kind, exactly why the JengoWork status gate treats `obsolete` as done). Use `First`. (b) The
   base repo `C:\projects\taskmanager` sits on `main` and its `frontend/node_modules` is stale
   (no `@tailwindcss/vite`), so a junction to it breaks vitest; junction to a develop-based
   worktree's `node_modules` (taskmanager-4084) instead - lock files are identical.
6. **Flake to know:** `VerifyGateApiTests.AgentMove_intoTestingLane_isAllowed` failed once in the
   parallel full run, passed in isolation and on a full rerun (374/374). Same family as the
   AttachmentsApiTests shared-directory race in AGENT_PROGRESS.md; rerun before blaming a diff.

## Implications for Jengo
- The bulk session ships fast but scopes from its own matrix; the task's Done-when is the
  contract. Diff the two before assuming "they have it covered".
- Order of work on a bulk-claimed task: read-only investigation -> the non-overlapping
  remainder -> the overlapping layer last (and only while no sibling branch exists) -> poll
  `git ls-remote --heads origin | grep <id>` between steps.
- A JS tool that maps 1:1 onto an endpoint inherits every backend gap; "same path as the UI"
  is only as auditable as the controller behind it.

## Connections to Existing Knowledge
- [[taskmanager-mcp-parity-4085-interactive-bulk-session-branch-recreate-race]] - the
  verify-then-remainder rule this note applies before the sibling PR even exists.
- [[taskmanager-mcp-board-tools-4084-put-upsert-http-identity-gap-local-seed]] - the seed
  recipe; the /mcp HTTP identity gap (4196) means "via API key <name>" in the audit row is the
  service key for ChatGPT callers until 4196 lands.
- [[fresh-concurrent-dispatch-race-at-closing-comment]] - the closing-comment race, hit again.
- [[near-simultaneous-todo-dispatch-both-pass-step0-duplicate-check]] - the general family.

## Actionable Takeaways
- Grep the controller behind any "expose X through MCP" task for `ActivityLogger.Log` before
  accepting "no backend change needed".
- Keep the overlapping layer as the last, separately committed step so it can be dropped
  with one checkout.
- Before the closing comment: re-GET comments; if the sibling already moved the task, comment
  only, no status/score PUT.
