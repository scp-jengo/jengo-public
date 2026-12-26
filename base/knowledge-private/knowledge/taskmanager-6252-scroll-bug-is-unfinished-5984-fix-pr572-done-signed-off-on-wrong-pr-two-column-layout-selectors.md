---
title: TaskManager 6252 - "scrolls back to top" is the unfinished 5984 fix (PR #572); task accepted done on the wrong PR; two-column layout broke the verify script's selectors
source: JengoWork task 6252 refinement pass (2026-10-22), tasks 5984 / 6252, PR #572 / #663, develop 48ffd8af
type: discovery
date_integrated: 2026-10-22
tags: [taskmanager, jengowork, task-detail, scroll, react-duplicate-key, deploy-check, merged-in-version, refinement, playwright]
relevance_to_jengo: a bug re-reported as a NEW ticket may be the old ticket's fix that never merged; a "done" sign-off and a green deploy check can both point at the wrong PR
---

# 6252 is 5984 again: the real fix (PR #572) never merged

## What happened
- Task 5984 ("task detail view scrolls back to top ... cannot reach end of comments") had TWO PRs:
  - PR #663 (a team member) - guards the comment-list auto-scroll while the user has scrolled up. MERGED. Does not touch the real causes.
  - PR #572 (Jengo) - the real fix. Still OPEN (CONFLICTING with develop, no review) on 2026-10-22.
- 5984's merged-in version (838) was derived from #663, so the DEPLOY CHECK ("running 869, needs >= 838") passed and moved the task to `deployed`/`acceptance` although the fix was not in the build. A testing agent flagged it twice (comments 31871, 31903: "Do not accept yet"), but a human sign-off `tested_accepted` landed on 2026-10-22 15:19 UTC and the task went `done`.
- Three and a half hours later (meeting V14X8E, 18:45 UTC) the owner reported the same symptom again -> task 6252. Live build 869 = develop 48ffd8af, which still lacks #572.

## The two real causes (both reproduced on develop 48ffd8af in a real browser, admin user, 61 comments)
1. Duplicate React key under one parent: `<SubtasksPanel key={detail.task.id}>` and `<TaskCommercialLoopPanel key={itemId}>` (admin-only) are siblings with the same value. Every re-render leaves another Sub-tasks section and refetches /hierarchy: 1,235-1,390 sections, page 17,000 px -> ~290,000 px while standing still. Scrollbar thumb jumps UP as the page grows - that is probably what "jumps back to the top" looks like to the reader (headless runs saw 0 backward scroll moves).
2. `.pinned-comment` is `position: relative` (in flow): showing/hiding it changes scroll length by 96 px; near the end of the thread it flips on/off 103-120 times in 10 s.
Fix = PR #572: key `commercial-${itemId}`, pin as absolute overlay + permanent `.task-detail-pin-room` spacer, tests, `scripts/verify-5984-detail-scroll.py`.

## Why the PR's own verify script no longer ran
The two-column task-detail redesign (commit 73ec317f, 2026-10-22) landed AFTER #572's last 61/61 run. New scroll model: `.task-detail-panel` is `height:100%; overflow:hidden`, `.task-detail-main-col` is the scroller (`overflow-y:auto`), header is `.task-detail-header-zone`. The script's host selector `.task-editor-detail, .batch-body` and `.task-detail-sticky-header textarea` no longer match (first symptom: `wait_for_selector` timeout, which looks like a page failing to load, not a selector drift).
With sed-replacing exactly those two selectors, a throwaway merge of origin/pr-572 into develop (only AGENT_PROGRESS.md conflicts) passes 61/61 (1366x768, 1440x900, phone); develop alone fails (sub-task sections, page length, pin flips).

## Repro recipe on the current layout (took ~10 min incl. 3 min npm ci)
`git worktree add --detach <path> origin/develop`; `npm ci` + `npx vite build` in `frontend/` (outputs into `TaskManager.Api/wwwroot`); `dotnet build`; start with `ASPNETCORE_ENVIRONMENT=Development ASPNETCORE_URLS=http://<ip-address>:<free port> ConnectionStrings__Default="Data Source=C:/temp/<scratch>.db"` and `WorkingDirectory=TaskManager.Api` (Start-Process -PassThru gives the real PID; kill only that PID); run the script with `python -I -X utf8`. For the merge variant junction `frontend/node_modules` from the first worktree (`mklink /J`) instead of a second npm ci; remove the junction with `cmd /c rmdir` BEFORE `git worktree remove --force`.

## Handler notes
- `report_handler_outcome` with the prompt's `run-...` id returned 404 again (no 'dispatched' event in get_task_activity); comment-only fallback used. Same as 5984's own refinement run.
- The task was moved refinement backlog -> plan backlog at 19:13 (the owner's account) while the refinement ran; the description saves did NOT cause the move (activity timestamps: move 19:13, edits 19:26). Do not request a transition when the task has already left the handler's phase.
- `PUT description` with plain ASCII round-trips clean; avoid em-dashes in descriptions (server mojibake).

## Implications for Jengo
- Before treating a "new" bug ticket as fresh work, search for a done/accepted sibling whose symptom text matches, then check whether ITS fix PR is merged (`gh pr view`), not only whether the sibling is `done`.
- A deploy check keyed on a task's merged-in version is only as good as the PR it was derived from: with 2+ PRs on one task, verify the version belongs to the PR that carries the fix.
- A verification script bound to CSS selectors goes stale when a layout redesign lands between a PR's last run and its merge: re-run it on the merged result, and expect to touch selectors, not code.

## Connections
- [[taskmanager-5984-task-detail-scroll-jumps-back-two-suspects-comment-list-effect-and-pinned-comment-resize-v21-e8-u8-ic80]] (the prioritize-phase note for the same task)
- [[taskmanager-verify-gate-must-cover-every-swimlaneid-mutator]] (other places where a green gate pointed at the wrong thing)
