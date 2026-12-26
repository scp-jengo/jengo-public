---
title: TaskManager testing-lane fresh run (task 5441) - a live read-only look with the agent key can hit 429 and screenshot the login wall (false "no row"), test_confidence at threshold auto-advances to acceptance, and a local Escape handler loses to a document-level one
source: JengoWork task 5441 (TaskManager board 3), TESTING dispatch 2026-10-15, develop 8f69ada, live v556 (4412a40)
type: pattern
date_integrated: 2026-10-15
tags: [taskmanager, testing-lane, playwright, agent-key, rate-limit, 429, auto-advance, escape-handler, scratch-instance, sprint]
relevance_to_jengo: A tester that sees "the element is missing" on the live site must look at the screenshot and the 429s before calling it a defect; and the testing PUT may advance the task by itself.
---

# What happened

Task 5441 (Plan header sprint line + Add to / Remove from sprint) had no "How to test" section, so the spec's
"Required behavior" was the test script. Fresh independent run on develop 8f69ada: backend sprint tests 93/93,
`TaskDetailPanel.test.tsx` 158/158, `npm run build` (tsc -b + vite) clean, real Chromium on a scratch instance
39/39, plus a read-only look at the live site. Routed to acceptance at test_confidence 72 -> 82.

## 1. Live read-only check with the agent key: a 429 looks like a missing element

Recipe: Playwright context with `ctx.route(BASE + "/**", lambda r: r.continue_(headers={**r.request.headers,
"authorization": KEY}))`, open `/board/<ref>/task/<publicId>` for a Plan-stage task and read
`[data-testid="task-sprint-row"]`. Pick the tasks from `GET /api/boards/3/items` (filter `swimlaneId==35`, read
`sprintId`) and map the id to a status with `GET /api/boards/3/sprints`. Never click Add/Remove: sprint changes are
human-only and would write to production.

Trap: three task pages loaded back to back made the key hit the rate limit. One page then answered 429 on its
API calls and the screenshot showed the **JengoWork "Sign in with IAM" wall**: `.task-detail-panel` count 0 or 1,
no sprint row, `pageerror: 429`. That looks exactly like "the feature is missing on live" but is not. Before
calling a live defect: open the screenshot, check `page.on("pageerror")` for 429, retry the SAME task once
(it rendered "Sprint 4 - Ended" the second time for a sibling task; the first task's own retry hit the login wall
again, so give the key a pause rather than looping). A `curl` of the same key moments later printed HTTP 200 for one
call and returned an empty body for the next identical call (`json.load` raised) - the same empty-body shape as
[[jengowork-write-429-empty-body-check-http-code-not-err-key-3900]]; check the HTTP code, not just the body.

## 2. The testing PUT can advance the task by itself

With intent 80 / impl 84 / review 80 already set, `PUT {"test_confidence":82}` alone answered
`status: acceptance` and the task showed two server comments ("advance hold self-cleared" and "auto-advanced to
acceptance"). The explicit `PUT {"status":"acceptance"}` that followed was a harmless no-op. Order that worked:
post the evidence comment FIRST (board 3 answers 200 with a `gate:comment` body otherwise, see
[[taskmanager-5441-conflict-resolved-squash-dropped-sibling-plan-button-trigger-dialog-stays-review-to-testing-comment-gate]]),
then PUT the score, read `.status.status` off that response, then GET to confirm.

## 3. Escape in a popup inside a panel closes the whole panel

The Add-to-sprint picker has its own `onKeyDown` Escape handler on the wrapper span (`setSprintPickerOpen(false)`),
but `BoardView`/`App` listen for Escape on `document` and close the task panel (URL goes to `/board/<ref>/full`),
so Esc closes the panel too. A probe that asserts "picker count == 0 after Esc" PASSES for the wrong reason
(the whole panel unmounted): assert the panel is still there, or record both. Clicking outside the picker does
not close it either; only the toggle, Esc (with the side effect) or picking a sprint does. Cosmetic, not in the
spec; reported as a minor note. Fix pattern for the implementer: `e.stopPropagation()` in the local handler plus
a capture-phase document guard, or check `defaultPrevented` in the global listener.

## 4. Triage of a red full suite you did not cause

Full frontend vitest: 987 pass / 15 red, all in `HumanAttentionView.test.tsx` (+ one flaky
`ChecklistGateSettings` case). Root cause `api.boards is not a function` raised at `TaskDetailPanel.tsx:352`, a
line that dates from df563a1 (Sept) - `git log -S"api.boards().then(setBoards)"` / `git blame -L` proves it is
not 5441; the slide-over tests (5534) mount the real panel with an api mock that has no `boards`. Always run
that two-command provenance check before attributing a red test to the task under test.

## Scratch instance (unchanged recipe, order that worked here)

fresh detached worktree off `origin/develop` -> `dotnet build --no-incremental` (50 s) -> `dotnet test --no-build
--filter FullyQualifiedName~Sprint` -> `npm ci` -> vitest -> `npm run build` (writes `TaskManager.Api/wwwroot`) ->
`dotnet build` again (3 s) -> `Start-Process dotnet bin/Debug/net10.0/TaskManager.Api.dll -WorkingDirectory
TaskManager.Api -PassThru` on <ip-address>:5844, PID stored, killed by PID only. A CLOSED sprint on a Plan-stage task
cannot be produced through the API (end returns the task to planned and detaches it), so the test did one
`UPDATE Sprints/WorkItems` on the scratch sqlite to see the "Ended" badge with no buttons.
Release the worktree at the end (`git worktree remove --force`).

Related: [[taskmanager-review-live-verification-recipe-scratch-instance-dev-login-playwright-4773]],
[[taskmanager-4687-testing-lane-four-eyes-agent-key-cannot-prove-two-person-flow-live-local-instance-of-deployed-sha-sqlite-seed]].
