# TaskManager 5262: Planning-exit gate (PR #313) - a lane-name-keyed gate lands on every live board

Reviewed and merged 2026-10-12 (follow-up to merged PR #306; squash 8d30228 on develop, task moved to testing, review_confidence 80 / test_confidence 76).

## What the PR does
`SprintAutoAttach.CheckSprintRequiredAsync` refuses `planned -> todo` (422 `sprint_required`, `missing:["sprint"]`) unless the task has a sprint, the board has an active sprint (auto-attach picks it up) or the task is an epic parent. It sits in `VerifyGateService.CollectChecklistGateViolationsAsync`, so the move, batch transition (`POST /items/{id}/transition`), ClickUp-v2 status PUT, actions preview, `EvaluateGatesAsync` (also used by the confidence auto-advance) and the approval execution (409 in `WorkflowApprovalsController.Approve`) agree. Backward moves, other lane pairs, cross-board moves and the Start move (its tasks are assigned first) never reach it. It deliberately supersedes task 4029's "the move never blocks".

## Blast radius (the part a diff read cannot show)
The gate matches lanes by NAME (`AppliesTo`), not by the v2 marker lane that fences the DoR/DoD "none configured" gates. A read-only pass over the live API (agent key, `GET /api/boards`, `/swimlanes`, `/sprints`) showed 79 of 79 boards have both a `planned` and a `todo` lane and every board has zero sprints (board 3: 3 tasks in planned; board 2: 18). So after the release every planned -> todo move is blocked until someone starts a sprint on that board. That is what the 2026-10-10 spec asks for, but the release note and a "start Sprint 1 on the active boards" step must go with it. Technique for any lane-name or kind keyed gate: count the live boards that match and whether the prerequisite exists on any of them BEFORE approving.

## Review recipe that worked (about 25 minutes)
- Boot the built dll directly on a scratch DB: `dotnet bin/Debug/net10.0/TaskManager.Api.dll` with env `ASPNETCORE_ENVIRONMENT=Development`, `ConnectionStrings__Default=Data Source=...`, `ASPNETCORE_URLS=http://localhost:<free port>`; log in with `GET /api/auth/login` (dev-user cookie). Port 5230 belongs to Lango on this host - never reuse it. Git Bash `$!` is not the Windows PID: find the owner with `Get-NetTCPConnection -LocalPort`, kill only that PID.
- Browser: a throwaway `vite.review.config.ts` using `mergeConfig` to override `server.port` and the `/api` proxy target, deleted afterwards; the board is addressable as `/board/{id}` (integer ids resolve). Dragging a card with Playwright: grab at the card's left edge, release over the lane BODY just right of the vertical label (releasing on the label hit the neighbouring lane).
- Quirks that cost time: `POST /api/items` ignores `parentId` (link an epic child with `PUT /api/items/{id}` which requires `title`); there is no `GET /api/items/{id}` (use `/boards/{id}/items`); the item DTO carries no sprintId (use `/sprints/{id}/tasks`); `POST .../sprints/{id}/end` returns 200 with `finished:false` and the sprint stays active when an unfinished task fails a gate on its return move (my scratch tasks lacked the planned-lane DoR).
- Baseline compare: the same 3 `WorkflowPolicyEngineApiTests` and 34 `AppSidebar`/`TaskDetailPanel` vitest failures were identical on develop 8e48eaa (detached worktree, node_modules junction removed with `cmd /c rmdir`, never `Remove-Item -Recurse`).

## Left open (in the task comment)
- `GateBlockedDialog` shows the heading "Scores required" and a "Set scores & retry" button for ANY 422 gate with a `missing` array, and offers "Move anyway (override)" although checklist gates ignore `override` - applies to DoR/DoD/epic/sprint gates alike.
- A hard gate on all boards, no per-board switch: the owner's call if he wants one.
- No regression test for the agent-denied legacy `/close`.

Related: [[taskmanager-4029-sprint-entity-already-on-develop-todo-review-needs-busy-plus-comment]], [[taskmanager-sprints-4012-sibling-4029-comment-thread-holds-the-decision]].
