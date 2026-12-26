# TaskManager 6038 testing pass: fix merged but not on live, so test a real local instance (A/B by label x)

Date: 2026-10-21. Board 3, task 6038 (sidebar indent, round 2 = PR #672, merged as c3909a42). Dispatch: `review ready -> testing backlog`, role = independent tester (test only, no code edits, no merge, never `human_acceptance`).

## Situation
- Live `/api/version` = v822 (9f266a06); `git merge-base --is-ancestor c3909a42 9f266a06` is false, so the test environment does NOT contain the fix. A tester who only looks at live would see the old bug and call a good fix failed, or call it untestable.
- Upstream scores 80/78/80 (intent/implementation/review). The routing rules live in jengo-agi `BuildTestingTaskPrompt` (AgentCoordinator.cs): A = concrete failure -> todo; B = all four scores >= 80 -> acceptance; C = anything else -> stay in testing with an honest `test_confidence`. Implementation 78 < 80 forces C regardless of how the test went. `PUT {"test_confidence":75}` with no status key kept it in `testing backlog` (response echoes the score, status unchanged).

## Recipe: real local instance of develop (about 10 min, no repo edits)
1. `git worktree add --detach C:/projects/test-<task> origin/develop`; report it to `http://localhost:8199/api/agents/<agent>/worktree`.
2. `cd frontend && npm ci` (own node_modules, ~3 min; do not junction the base clone, it is incomplete). `cd TaskManager.Api && dotnet build -c Debug` (~1.5 min).
3. `npx tsc -b` shows develop's own type errors (here HumanAttentionView.test.tsx:735 TS6133, which also fails `npm run build`). Build the SPA anyway with `npx vite build` (outputs into TaskManager.Api/wwwroot, skips tsc).
4. Start the backend on a private port with a throwaway DB: `ASPNETCORE_ENVIRONMENT=Development ASPNETCORE_URLS=http://localhost:5988 ConnectionStrings__Default="Data Source=C:/temp/<x>/test.db" dotnet run --no-build --no-launch-profile` (Development + `Auth:DevUser` = the owner enables the login bypass). Check `/api/version` shows the develop sha.
5. Sign in: `GET /api/auth/login?returnUrl=/` sets the cookie (a `requests.Session` works for seeding, Playwright for the browser).
6. Seed through the REST API: `POST /api/projects {name}`, `POST /api/projects/{id}/folders {name}`, `POST /api/boards {name, projectId, folderId}`, `PUT /api/projects/{id}/move {parentProjectId, folderId}`.
7. Playwright (python, `python -I`): the sidebar tree is hidden until the board switcher is clicked (click the current board name in the sidebar header). Measure the x of each label's first glyph with a `Range` over the text node, not the element box (icons and padding hide the real label start).
8. A/B in the same app: `git checkout <old-sha> -- frontend/src/AppSidebar.tsx`, `npx vite build`, re-measure (the backend serves wwwroot from disk, no restart), then `git checkout origin/develop -- frontend/src/AppSidebar.tsx`. Result: board label x=54 (left of Project label 64) before, x=78 after.
9. Evidence image: compose before/after with PIL, upload with `POST <internal-url><id>/attachments` (multipart `file=@x.png`, API key header) -> 200 with `latest.id`.
10. Clean up: stop only the listening PID (`netstat -ano | grep :5988`, `taskkill //F //PID n`; the `dotnet run` parent exits by itself), then `git worktree remove --force`.

## Gotchas
- `/api/approvals` returns 403 for the dev user on every page load: console noise, not a regression.
- `npx vitest run 2>&1 > file` sends stderr to the terminal (order matters); use `> file 2>&1`.
- Python print of `inner_text` with emoji needs `PYTHONIOENCODING=utf-8` on this host.
- Full frontend suite on develop 7d996ba5: 1262 pass / 93 fail in 18 files (BoardView*, SprintsView, TaskDetailPanel, HumanAttentionView, TasksView.timeline, WorkflowSkipAhead): the standing baseline, none are sidebar files. Sidebar suites: 107/107.
- The build agent's 15:00 UTC release run failed separately on SprintsView.tsx(757) TS1117 in release commit 62697a11; develop HEAD itself only has the HumanAttentionView error.

## Reuse
For any UI fix that is merged to develop but not deployed, a tester can still produce real-browser evidence by running the develop build locally; state plainly that the deployed test environment was not exercised and score `test_confidence` below 80 (this pass: 75), so the task stays in testing until a deploy lets a human check live.

Related: taskmanager-6038-review-round2-pr672-merged-sidebar-indent-real-browser-harness-tailwind-root-junction-cleanup-develop-tsc-error, taskmanager-6073-reverted-pr585-rework-pr625-45-red-tests-on-develop-are-baseline.
