---
name: jengo-agi-intake-creates-on-jengowork-todo-lane-422-backlog-default-3555
description: Fix for the broken intake-then-dispatch pair (PR <github-org>/jengo-agi#210) - intake now creates on JengoWork; a bare create in the 'todo' lane is a 422 score gate, so the JengoWork intake path defaults to 'backlog'. Also JengoWork create quirks (409 duplicate title, tags ignored, lane kinds via api/boards/{id}/swimlanes).
metadata:
  type: project
---

Task 3555 fixes the bug written up in [[jengo-agi-intake-dispatch-real-clickup-vs-jengowork-mismatch-3152]]:
`POST /api/intake/task` created on ClickUp.com, `POST /api/tasks/dispatch` only reads JengoWork, so every
immediate dispatch 404'd. The fix (PR #210) adds `TaskIntakeService.CreateJengoWorkTaskAsync` and routes the
HTTP path (`ProcessAsync`) through it; `CreateTaskAsync` (ClickUp.com) stays for the in-process callers.

**The trap the ticket did not mention:** its plan was "same name/description/status/tags payload, JengoWork
key and URL". But JengoWork's `POST /api/v2/list/{id}/task` runs the same score gates as a lane move
(task 1569 Gate 0). On board 1 the `todo` lane has `laneKind: inprogress`, and creating into any
refinement/ready/inprogress/review/testing lane without value + effort + intent_confidence answers HTTP 422
("must be set to create a task past backlog/needs input"). `TaskIntake:DefaultStatus` is `todo`, so a
literal port of the ClickUp payload would have failed on every call. An external caller has no honest scores,
so the JengoWork path uses its own `TaskIntake:JengoWorkStatus`, default `backlog` (an `intake` lane, ungated).
Side effect worth knowing: dispatching such a task starts a BACKLOG (refinement) agent, not an implementer.

Other JengoWork create-endpoint facts found while doing it (ClickUpV2Controller.CreateTask):
- A second task with the same case-insensitive title on the same board is a 409 with `existingId`. Intake
  reports it as a failure naming that id rather than returning it as a "duplicate" (dispatching an old, possibly
  finished task would be wrong).
- `tags` in the body are silently ignored (the record has no Tags member); `priority` accepts 1-4.
- The route is `list/{listId:int}`: a ClickUp list id (901214097647) overflows int32 and simply 404s, so the new
  method rejects non-numeric ids up front (also keeps user input out of the URL path).
- Lane kinds are not in the v2 API; read them from the native `GET /api/boards/{id}/swimlanes` (`laneKind`).
  Statuses with `laneKind: none` (e.g. `draft`) are never polled and ungated - the safe lane for live test tasks.
- Agents cannot delete tasks (DELETE /api/v2/task/{id} is 405), so a live verification leaves a leftover.

**Deploy gotcha (again):** `appsettings.json` is excluded from self-deploy, so new keys added there never reach the
live file ([[jengo-agi-appsettings-json-excluded-from-deploy-vault-injection-masks-live-value]]). The new
settings therefore also carry the same values as in-code defaults (board 1, backlog) - the fix works after a plain
deploy without editing the live box. This is a deliberate exception to 3835's "never guess a board": board 1 is a
documented intake default for a new dedicated setting, not the borrowed poller list.

**Verification pattern that worked without deploying:** a throwaway xUnit test that builds the real service with a
real `IHttpClientFactory` and status `draft`, run once against tasks.a client project.com; then call the LIVE
orchestrator's `/api/tasks/dispatch` for the created id. A 503 "no capacity" proves the lookup passed (a bogus id
gives 404 "not found on jengowork"), which separates the two failure modes when no agent slot is free.

Related: [[jengo-agi-tasks-dispatch-requires-existing-jengowork-task-3152]],
[[jengowork-createtaskasync-no-scores-plus-inconsistent-autoadvance-2585]].

## Review outcome (2026-09-24): PR #210 merged (0a76c17), not yet deployed

Approved after re-running build + 321/321 tests, re-reading live task 4039, and re-reading board 1's lane kinds
(`todo` = inprogress/gated, `backlog` = intake/ungated). Two consumer-side consequences found by reading Sinema's
`AgentSessionService` (sinema-3152), neither a blocker, both worth knowing before the first live run:
- **Prompt mismatch:** `/api/tasks/dispatch` maps status -> prompt (`todo` TODO, `review` REVIEW, `backlog` BACKLOG,
  anything else falls to TODO). An intake task now lands in `backlog`, so an immediate dispatch runs the BACKLOG
  (refinement) prompt; Sinema's doc assumes the TODO prompt and compensates only via its own "ignore the template" text.
  `draft` would give the TODO prompt but is laneKind none, so the poller never picks drafts up.
- **Duplicate title = 409 on JengoWork:** the check spans ALL tasks on the board (done ones too), unlike ClickUp.com.
  Sinema titles are `Sinema agent session: <goal>`, so re-running an identical goal fails intake. Fix belongs in the
  caller (unique suffix), not in intake.
Review technique that paid off: to judge a "backlog vs todo" default, read the callers' own docs/prompts
(here Sinema) rather than only the fixed repo; the diff was correct, the semantics gap lived one repo over.
The JengoWork status PUT also 422s `{"gate":"comment","missing":["comment"]}` until a comment is posted first.
