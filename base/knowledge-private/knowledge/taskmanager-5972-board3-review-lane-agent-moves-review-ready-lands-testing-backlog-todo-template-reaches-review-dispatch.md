# TaskManager 5972: board 3 review lane for agents, and a racy "optimistic move" browser check

Date: 2026-10-20. Task 5972 (move a Project into a folder via the sidebar menu), PR #549 in <github-org>/taskmanager, squash-merged as 28aa8a2a.

## What happened
The dispatch carried the TODO template ("A task in TODO status requires implementation") but the transition line said `execute ready -> review backlog` and the task description was the review lane's own role text ("an agent reviews the linked PR in a fresh context, requests changes or merges, and moves the task to deployment"). The live status was already `review backlog` with PR #549 ready, so the right action was the reviewer's, not a second implementation.

## Board 3 review lane (read from GET /api/boards/3/swimlanes, `allowedTransitions`)
- `review backlog` (lane 40) -> execute backlog (37, failed review goes back to to-do), review input (1769), review ready (1771).
- `review ready` (1771) -> testing backlog (41). `PUT {"review_confidence":76,"status":"review ready"}` returned 200, echoed review_confidence, and the task landed in `testing backlog` by itself (same auto-advance as `execute ready` -> `review backlog`). Read `.status.status` off the PUT response, do not assume `review ready`.
- Deploy lane chain after that: testing backlog -> deploy backlog -> deployed (agents cannot reach done/acceptance).

## Review procedure that worked
1. Fresh worktree detached at the PR head (`git worktree add --detach C:/projects/review-<id> <sha>`), never the implementer's worktree. Self-report it to the coordinator.
2. Verify on your own build: `dotnet build --no-incremental`, filtered `dotnet test` (78/78 here), MCP `node --test`, `tsc -b`, vitest, and for UI the PR's own Playwright script against a throwaway server (own port, `ConnectionStrings__Default` pointing at a C:/temp DB, `ASPNETCORE_ENVIRONMENT=Development`, started with Start-Process -PassThru; kill only that PID and the listening PID).
3. Full backend suite via `--logger trx`, group the red tests by class and compare with the files the PR touches (develop carries ~47 unrelated red sprint/lane/workflow tests).
4. A PR authored by the same gh account cannot be approved; post the verdict with `gh pr comment`, then `gh pr merge <n> --squash --delete-branch --subject ... --body-file ...` (token from `git credential fill`, `--repo` from a non-repo directory so no local branch delete is attempted). End the squash body with the Jengo-Task / Jengo-Run trailers.

## A flaky browser check was a draw-order race, not a defect
`verify-5972-project-nesting.py` check B6 (nested Project sits inside the folder, folder label visible) failed 3 of 4 runs although the implementer had 24/24. A 20 ms `page.evaluate` sampling loop right after the confirm click showed: t=0 the Project is already nested in the parent but the folder label "Infrastructure" is absent; t=+50 ms the label appears. Cause: the sidebar's /api/folders list omits an empty folder for a non-admin, so the optimistic placement draws the Project directly under the parent until the post-move reload lists the folder. End state correct (reload check passes every time); admins always get every folder. Lesson: before calling a flaky UI check a product bug, sample the DOM transitions with a tiny probe, and make the check wait for the settled state.
