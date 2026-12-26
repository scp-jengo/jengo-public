---
title: TaskManager 5996 - Approve/Reject on input lanes (PR #571): a failed lane-list fetch is the "intermittent" header, Playwright route() misses service-worker requests, ready-lane cascade stopped at implementation_confidence 72
source: JengoWork task 5996 (board 3), execute pass after a failed testing-lane run, 2026-10-21
type: pattern
date_integrated: 2026-10-21
tags: [taskmanager, lane-aware-header, playwright, service-worker, board3, auto-advance, intermittent-ui]
relevance_to_jengo: Explains why a lane-driven button can be missing on one visit and present on the next, how to prove that in a real browser, and how a task that reached acceptance unmerged is put back into the pipeline.
---

# TaskManager 5996: Approve/Reject on input lanes

## Situation
Meeting ticket: "decide / needs input" tasks showed no Approve/Reject, and the button was there "intermittently".
PR #669 (merged, live v869) only handled lanes WITHOUT a lane type; live board 3 has typed lanes everywhere, so it
changed nothing there. The testing-lane agent failed it and sent the task to `execute backlog` (comment 31870); a
ready-lane auto-advance then walked it `execute ready -> review ready -> testing ready -> deployed -> acceptance` in
two seconds (21:15:08-10) with nothing built. Open since 10-20: draft PR #571 (own branch, input-lane buttons),
#550 (approval-lane targets, mergeable), draft #599 (styling).

## What the intermittent header was
`LaneAwareTaskHeader` returns null unless `currentLane` is found; `currentLane` comes from `lanes`, which
`TaskDetailPanel` filled with `api.swimlanes(boardId).then(setLanes)` and NO catch. One failed request = empty lane
list = no header and no buttons until the task is reopened (plus an unhandled rejection). Fix: `loadLanes(attempt)`
retries twice (1 s, 2 s), guarded by the effect's `cancelled` flag. The other cause (buttons render but a click does
nothing because `transitions` is empty) is PR #550's disabled-with-reason state; the input lane has its own
(`inputDecisionDisabled`).

## Proving it
- Unit: `swimlanes.mockRejectedValueOnce(...).mockResolvedValue([...])` + `vi.useFakeTimers({shouldAdvanceTime:true})`
  + `advanceTimersByTimeAsync(1100)`; revert the fix with `git apply -R` and confirm the test goes red.
- Browser: `page.route()` does NOT see requests a service worker handles (the PWA registers one). `route.abort()`
  never fired (counter 0) until the context was `new_context(service_workers='block')`. Then aborting the first lane
  request of a direct `/board/<ref>/task/<id>` load kills the BOARD's own request and the page never mounts the
  panel: load the board first, arm the route, then open the task from its card (`get_by_text(title).click()`).
  Count-based abort (first 2), expect >= 3 requests.
- Console accounting: the two deliberate aborts show as `net::ERR_FAILED`; the non-admin dev user gets
  `403 GET /api/approvals`. Allow exactly those, nothing else.
- Baseline: pristine develop worktree + `mklink /J` node_modules, both suites in parallel with
  `--reporter=json --outputFile`, diff failing test NAMES (1304/94 vs 1284/95, none only on the branch).

## Pipeline notes
- A task at `acceptance` with unmerged work goes back with `invoke_action execute` target lane 37 + the comment IN the
  call, then `PUT {"implementation_confidence":N,"status":"execute ready"}`. With implementation_confidence 72 the
  task stopped at `review backlog` (fresh GET); with 80 (and review 85 pre-set) the same move had cascaded to
  acceptance. Consistent with a threshold of 80 on implementation_confidence, not proven.
- A previous session's scratch server (`TaskManager.Api.exe`, started 15:17 from the worktree's own bin) blocked the
  rebuild (MSB3027 "locked by TaskManager.Api (21484)"): check `ExecutablePath`/`CreationDate`, stop that PID only.

## Connections
[[taskmanager-board3-failed-review-back-step-needs-in-call-comment-no-todo-status-5993]],
[[taskmanager-review-live-verification-recipe-scratch-instance-dev-login-playwright-4773]],
taskmanager-5972-board3-execute-backlog-agent-moves-only-execute-ready-review-status-missing-orphan-worktree-adopted.
