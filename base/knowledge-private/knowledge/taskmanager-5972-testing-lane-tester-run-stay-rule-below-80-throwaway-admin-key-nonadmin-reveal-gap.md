# Testing-lane run on TaskManager board 3: stay rule, deploy-state check, throwaway server + admin key, a reveal gap

Task 5972 (nest a Project in a folder of another Project, PR #549 merged as 28aa8a2), tester dispatch 2026-10-20.

## The dispatch is a TODO-template wrapper around the lane's own instructions
- Transition context said "review ready -> testing backlog", moved by an automatic fire retry; the prompt template was still the TODO one (merge/PR/"move to review" steps, a confidence block naming `implementation_confidence`). The real brief is the task Description = lane 41 `automationInstructions` ("fresh independent tester, test only, record test_confidence, ONE comment, route as your testing-lane rules say").
- As a tester: do not edit, merge, or write `implementation_confidence`/`review_confidence`/`human_acceptance`. Set only `test_confidence` (PUT, read the echo), post ONE evidence comment, print `[TASK_SCORES: task=".." test_confidence=N]`.
- Routing rules live in `jengo-agi/Services/AgentCoordinator.cs` `BuildTestingTaskPrompt` (~line 8620): clear failure -> todo; all four scores >= board threshold (default 80) and tests pass -> acceptance; tests pass but ANY upstream score < threshold -> stay, comment, no status change. Lane 41 (`testing backlog`) allows transitions 37 (label "rework") and 1774 (`testing ready`) only (read `GET /api/boards/3/swimlanes`). Here IC 90 / impl 78 / review 76 -> stayed in `testing backlog` with test_confidence 80.

## Check what is actually deployed before choosing "the test environment"
- `GET <internal-url>` returned sha 73fd619 = one commit BEFORE the merge (28aa8a2), and the live `/mcp` tools/list had 117 tools without the new one. `C:\buildagents\taskmanager\build-status.json` showed the last run aborted ("cannot determine the remote HEAD") and a red test gate. So "test environment" = a local throwaway server built from the merge commit; the live-data acceptance items (nest project 2 under Company Software > Infrastructure) stay for a human after deploy.

## Throwaway TaskManager server recipe (UI + API + MCP)
- Fresh detached worktree at the merge sha; `dotnet build TaskManager.Api.Tests --no-incremental` (clean), `npm ci` + `npm run build` in `frontend` (writes into `TaskManager.Api/wwwroot`), `npm ci` in `mcp-server`.
- Run `dotnet bin/Debug/net10.0/TaskManager.Api.dll --urls http://<ip-address>:<port>` with cwd `TaskManager.Api`, `ASPNETCORE_ENVIRONMENT=Development`, `ConnectionStrings__Default=Data Source=<temp>.db`. Start it with PowerShell `Start-Process -PassThru`, save the PID, stop only that PID.
- `Auth:DevUser` signs in with NO role claims, so it is a plain member/owner, not admin, and `POST /api/apikeys` for an unscoped key is 403. To drive the MCP project tools, insert a row into `ApiKeys` directly (`UserId`=dev user id, `CreatedByUserId`, `Name`, `TokenHash` = SHA-256 hex UPPERCASE of the token, `Prefix`, `CreatedUtc`); the key then works against the scratch instance. The MCP SDK client can be imported by file URL from the worktree's `mcp-server/node_modules` (StdioClientTransport, env `TASKMANAGER_BASE_URL` + `TASKMANAGER_API_KEY`).
- Playwright (sync) gotcha: a route handler that `time.sleep()`s blocks the thread you use to look at the page, so an "optimistic update before the server answers" check silently fails. Store the route object, poke the page, then `route.fulfill()` from the main thread.
- Browser console 403 on `GET /api/approvals` is noise for the non-admin dev user, not a defect of the change under test; capture failing URLs (`page.on('response')`) instead of failing on any console error.

## Product finding (non-admin owner, empty nested target folder)
`confirmMove` in `AppSidebar.tsx` opens the target folder and its ancestors using the SIDEBAR folder list. For a non-admin that list leaves out folders without boards, so before the move it did not contain the empty target folders; only the inner folder id was stored (`taskmanager.expandedFolders = [17]`). After the move the outer folder shows (collapsed) and the nested Project is hidden until it is opened; reload keeps it hidden. A global admin (full folder list) should not hit this; not checkable with the dev user. The move itself is correct.
Same area: the endpoint binds camelCase `parentProjectId`/`folderId` (the task text said snake_case); an unknown-name body is read as "move to root" with HTTP 200.

## Verification housekeeping that worked
- Baseline compare: detached worktree of the parent commit, run only the red CLASSES there (47 red both sides, identical names via `diff`), same for the frontend failing files (106 red, identical per-file counts). Share `node_modules` with an NTFS junction, and remove the junction with `cmd /c rmdir` BEFORE `git worktree remove --force` so the target is not followed.
- A `( ... ) &` job started inside a `run_in_background` Bash call returns at once, so the harness announces completion immediately; wait with `timeout N bash -c 'until grep -q EXIT <log>; do sleep 10; done'` instead of trusting that notification.

Related: [[taskmanager-5972-board3-execute-backlog-agent-moves-only-execute-ready-review-status-missing-orphan-worktree-adopted]], [[review-lane-default-instructions-contradict-injected-tester-prompt-cross-repo-5024]], [[jengomail-dev-auth-bypass-sqlite-seed-verify]].
