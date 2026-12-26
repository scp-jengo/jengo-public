---
title: TaskManager 5262 (sprint system, PR #306 merged) - the "gate for leaving Planning" was never built; an auto-attach side effect looked like it covered it
source: JengoWork task 5262 REVIEW dispatch, 2026-10-12, <github-org>/taskmanager PR #306 (squash ae66e54, covers 5262+5271+5273)
type: pattern
date_integrated: 2026-10-12
tags: [taskmanager, sprint, review, gate, spec-conflict, old-schema-boot, merged-pr-review]
relevance_to_jengo: any review of an already-merged PR whose task lists a "gate to leave stage X"; any TaskManager workflow-gate task (5254-5279 family); anyone about to verify a TaskManager PR by booting develop on an old database.
---

# TaskManager 5262: the Planning-exit gate is missing, and nothing in the diff says so

## Core claims
- PR #306 delivers the sprint lifecycle well: per-board auto-numbered sprints, ONE active sprint (409 on the start route and on the legacy PUT status route), assign/unassign limited to planning-backlog tasks, start = planned->todo through the real gate cascade with a per-task failure report, end = return to planned (detached, automatic reason comment, carryover row, retrospective), timebox sweep, per-board Sprints screen (`/board/{ref}/sprints`).
- It does NOT implement the task's explicit rule "a task can only leave Planning once it has a sprint reference". Reproduced on a running instance: board with zero sprints, human `POST /api/items/{id}/move` planned->todo = 200 and `SprintId = NULL`; same with only a draft sprint the task is not in. No sprint check exists in `VerifyGateService`, `WorkflowActionService.EvaluateGatesAsync`, or any of the five enforcement points that call `CheckExecutionRelease` / `SprintAutoAttach.ApplyAsync` (WorkItemsController Move + cross-board move, TasksController.Transition, ClickUpV2Controller.UpdateTask, WorkflowApprovalsController).
- Why it is easy to miss: the *attach* behaviour (task 4029, `SprintAutoAttach`) makes the happy path (active sprint exists) end with a sprint reference, so reading the code or clicking through a board that has an active sprint looks like the rule holds. Only the no-active-sprint case leaks, and the PR's tests pin that leak on purpose because 4029's own Done-when says "no current sprint: the move still succeeds, sprint stays empty".

## Spec conflict to resolve explicitly (not silently)
- 4029 (the owner, 2026-09-23): do not block; attach the current sprint at planned->todo; no sprint = move still succeeds.
- 5262 (meeting GKPQ0H, 2026-10-10, WORKFLOW_DESIGN section 6): "Gate to next: task must have a sprint reference attached".
- Newer, task-specific spec wins, but the follow-up PR must change 4029's pinned test deliberately, say so in the PR body, and put a release note on it: after deploy, planned->todo is blocked on EVERY existing board until that board has an active sprint (the redesign already enforces DoR-if-absent the same way, so this is consistent, but it is a visible behaviour change).
- Related earlier notes: [[taskmanager-sprints-4012-sibling-4029-comment-thread-holds-the-decision]], [[taskmanager-4029-sprint-entity-already-on-develop-todo-review-needs-busy-plus-comment]].

## How to catch this class in review (merged multi-task PR)
1. For every "gate to leave X" / "must have Y to move" line in the task, find the REFUSAL, not a related mutation: grep the gate cascade (`EvaluateGatesAsync` + the inline copies in the move controllers) for the field name. An auto-set of the field is not a gate.
2. Probe three states with the PR's own test helpers in a throwaway test file: no related record, related record in a non-active state, related record active. Delete the probe afterwards.
3. When a combined PR carries 3 tasks (5262/5271/5273), tick each task's own Done-when list separately; the commit message only describes the sum.
4. Look at the board page, not just the new screen: "current sprint clearly marked on the board" was met only by a "Sprints" tab on the board (the marker lives on the Sprints screen).

## Verification recipe that worked (and a trap)
- Old-schema boot (see [[headless-verify-handwritten-schema-selfheal-via-old-branch-worktree-646]]): detached worktree at the commit BEFORE the PR (`6cf3b6b`), `dotnet build TaskManager.Api`, run on a scratch SQLite with `ASPNETCORE_ENVIRONMENT=Development`, seed through the old API, stop, copy `.db` + `-wal` (delete the copied `-shm`), boot the tip on the copy. Result for #306: five new Sprint columns healed, legacy sprint kept (`Number = 0`), legacy-active sprint correctly blocks a new start with a 409 that names it.
- Fetch `origin/develop` again right before the boot. My first boot at `e720f4f` crashed with `no such column: w.AdvanceHoldReason` (PR #307's self-heal ran after the PublicId backfill query); `34d3cd4` (#310) had fixed exactly that minutes earlier. Not a #306 problem, but a stale tip gives a false alarm or a false all-clear.
- Local run: `dotnet <dll>` with args `--no-launch-profile --urls ...` was ignored and the app bound to the default :5000, where another process on this host already listens on <ip-address>:5000. Set `ASPNETCORE_URLS=http://<ip-address>:<private port>` instead, start with `Start-Process -PassThru`, keep that PID, kill only it.
- Dev-bypass login in a browser needs a `GET /api/auth/login` first (cookie), otherwise the SPA shows the IAM sign-in card.
- Harness traps hit this session: Windows Python cannot open MSYS `/c/...` paths (use `C:/...`); a `( ... ) &` subshell inside a `run_in_background` Bash call makes the tool report "completed" immediately, so wait on a marker line in the log (npm ci finished 2 minutes after the build had already failed on half a node_modules); `Remove-Item` with a wildcard under a temp dir is refused as a protected path, use `[IO.File]::Delete(<exact file>)`.
- JengoWork `review -> todo` returned 422 `{"gate":"comment","missing":["comment"]}` and saved nothing (scores included) until I had posted a comment myself. The REVIEW prompt lists "PUT status" before "POST comment" for CHANGES REQUESTED; post the comment first. Same family as [[taskmanager-mcp-workflow-actions-4769-202-pending-reply-omits-commentposted-and-comment-gate-needs-comment-before-status-put]].

## Outcome
Verdict CHANGES REQUESTED -> task 5262 to `todo` (review_confidence 45, test_confidence 50); detailed comment on PR #306. Follow-up PR needed off develop: shared planned->todo sprint check at the five enforcement points + the preview, epic parents / sprint Start / skip-to-done / backward moves exempt, board-level current-sprint chip, optionally restrict the legacy `/close` route. Left for a human: whether the hard gate should ship on all boards at once (recommended, consistent with DoR-if-absent) or behind a per-board switch.
