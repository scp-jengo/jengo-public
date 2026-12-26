# TaskManager 6038: execute dispatch, PR merged mid-session, real-browser sidebar measurement

Date: 2026-10-21. Board 3 (Jengo Work), repo <github-org>/taskmanager, task 6038 "Fix indentation issue in JengoWork UI".

## What happened
- Dispatch: `plan backlog -> execute backlog` (automatic fire retry). the owner's comment said "PR #602 already implements the fix ... moving to execute to register the existing implementation".
- PR #602 (`baseDepth={depth + 1}` in `AppSidebar.renderProject`, 2 files, +21/-1) was OPEN/MERGEABLE/CLEAN when I started, 14 commits behind develop, no overlap with the sidebar files, no CI.
- While I verified it (worktree on the PR branch, develop merged in locally, tsc clean, sidebar suites 81/81, both new tests fail with the fix reverted) the owner merged it (10:45:25Z) and moved the card `execute backlog -> acceptance` (10:47:41Z, via the ChatGPT connector key), setting review_confidence 80 himself.
- Correct end state: no status move, no score write, my local merge commit never pushed (branch deleted). One new-information comment only (the real-browser measurement below).

## Reusable lessons
1. A TODO-template dispatch on board 3 can be a pure "register existing implementation" ask. Check `gh pr view <n> --json state` AND `GET /api/items/{id}/activity` before the FINAL write, not only at the start: the human merge + acceptance move landed ~7 minutes into the session. Do not push a develop-merge commit to a PR branch you have not re-checked as still OPEN. Complements the 6081 (prioritize) and 4350 (deploy) stale-dispatch notes.
2. Component tests only prove the `paddingLeft` arithmetic. A real-browser check needs a throwaway harness: add `frontend/harnessNNNN.html` + `src/harnessNNNN.tsx` that mount the real `AppSidebar` inside `SidebarProvider` with fixture props (copy the test's `me/board/project/folder` factories), run `npx vite --port 5199 --strictPort`, drive Chromium with python Playwright (`PLAYWRIGHT_BROWSERS_PATH=C:\ms-playwright` is already set; `python -c "import playwright"` works), measure `getBoundingClientRect().x` of the row svgs and label text. Delete the harness files and kill the vite PID (`netstat -ano | grep :5199.*LISTENING`, then `taskkill //F //PID`) before leaving; never commit the harness.
3. Measured result on develop 33b0d445 (sidebar open, 14 px step, 8 px base): Project row chevron x=16, icon x=40, label x=64. A board of that Project: icon x=30, label x=54. A folder of the Project: chevron x=30, icon x=54, label x=78. So "indented under the Project" holds for the chevron column; the board label still starts 10 px left of the Project label because a board row puts its icon in the chevron column of its level (same `depth * STEP + BASE` rule as folder rows). Moving labels right of the parent label would be a tree-wide design change, not part of 5977/6027/6038.
4. The base clone's `frontend/node_modules` in C:\projects\taskmanager is INCOMPLETE (missing react-i18next, lucide-react, @tailwindcss/vite): a junction to it gives dozens of TS2307 errors and a vitest startup failure, and vitest then writes `.vite-temp` into the base clone's node_modules through the junction. Remove the junction with `cmd /c rmdir` (never `rm -rf`) and run `npm ci --no-audit --no-fund` inside the worktree (about 3 min, 614 packages, C: had 36 GB free).
5. Full frontend suite on develop is red independently of the sidebar (17 files / 115 tests on 33b0d445: BoardView.*, SprintsView, TaskDetailPanel, ...). Sidebar suites (`src/AppSidebar*`) are 81/81 green on develop HEAD. Diff red names against clean develop before blaming a PR.
6. `git fetch` by another session moves `origin/develop` under a running session: `git checkout --detach origin/develop` for a baseline run landed on the merge commit of the very PR under review, which is how the merge was noticed. Re-check `gh pr view` after any surprise on `origin/develop`.

## Related
- taskmanager-6081-prioritize-dispatch-after-human-scored-and-advanced-task-activity-endpoint-first-ended-meeting-needs-md-id
- taskmanager-5972-board3-execute-backlog-agent-moves-only-execute-ready-review-status-missing-orphan-worktree-adopted
- taskmanager-6064-deploy-phase-handler-nothing-to-deploy-link-merged-pr-fills-merged-in-version
