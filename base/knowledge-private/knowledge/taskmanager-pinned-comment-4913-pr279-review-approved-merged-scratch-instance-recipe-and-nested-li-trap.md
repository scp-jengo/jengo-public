---
title: TaskManager 4913 pinned newest comment - PR #279 reviewed, approved, merged; scratch-instance review recipe and the nested-li selector trap
source: JengoWork task 4913 (board 3, TaskManager), REVIEW dispatch 2026-10-05
type: pattern
date_integrated: 2026-10-05
tags: [taskmanager, review, playwright, intersectionobserver, scratch-instance, comment-gate, jengowork]
relevance_to_jengo: any review of a TaskManager frontend change that needs a real browser; any "pin X until Y is visible" feature built on IntersectionObserver
---

# 4913 / PR #279 - approved and merged, plus how to verify a TaskManager UI change without deploying

## Outcome
PR #279 (<github-org>/taskmanager, develop) squash-merged as 18215a6; task moved review -> testing,
review_confidence 80, test_confidence 78. Implementation (author session) is described in
[[taskmanager-pinned-latest-comment-4913-nested-scroller-defeats-css-sticky-use-intersectionobserver-pinned-copy]].
Independent evidence: build clean, vitest 325 pass + the 33 known `AppSidebar.test.tsx` failures (file untouched),
own Playwright sweep (fullscreen task view and Batch Review, 1280x720 and 390x800; tasks with 14 long, 2 short,
1 one-line and 0 comments). Non-blocking nits left on the PR: unused `taskDetail.pinnedCommentLabel` key,
`aria-label` on the `role="button"` pin hides the comment text from screen readers, observer bottom inset
measured once (no re-measure on resize).

## Reusable recipe: scratch TaskManager instance for a real-browser review (no deploy, no repo pollution)
1. `dotnet build TaskManager.Api -c Debug` in the PR worktree; the frontend build writes to the git-ignored
   `TaskManager.Api/wwwroot`, so `npm run build` there is safe.
2. Start the DLL (not `dotnet run`, so the PID is the app) with PowerShell
   `Start-Process dotnet <dll> -PassThru` and env `ASPNETCORE_ENVIRONMENT=Development`,
   `ASPNETCORE_URLS=http://<ip-address>:<port>`, `ConnectionStrings__Default=Data Source=C:\temp\x.db`,
   `ASPNETCORE_WEBROOT=<worktree>\TaskManager.Api\wwwroot`. Kill only that PID afterwards.
3. Dev login = `GET /api/auth/login?returnUrl=/` in the Playwright context (Auth:DevUser), then
   `page.request` seeds everything: `POST /api/boards {name}`, `GET /api/boards/{id}/swimlanes`,
   `POST /api/items {boardId,swimlaneId,title,description}`, `POST /api/v2/task/{id}/comment {comment_text}`.
4. Fullscreen task view = `/board/{board.publicId}/task/{id}`. Batch Review has no URL: sidebar "All tasks"
   -> "Start review batch (N)". At phone width the sidebar is a drawer: click the `Toggle Sidebar` button first
   and press Escape after choosing "All tasks", else the drawer intercepts the next click.
5. `gh` for <ci-account> repos: the default shell GH_TOKEN is <ambient-account> (cannot see the repo). Use
   `printf "protocol=https\nhost=github.com\nusername=<ci-account>\n\n" | git credential fill` and take `password=`.

## Traps hit while verifying
- **Nested `<li>`:** the comment list's markdown renders bullet lists as `<li>` inside the comment `<li>`.
  `list.querySelectorAll('li')` then returns a 35px bullet, not the newest comment (427px), and produced a
  fake "pin off while the newest comment is hidden behind the Save bar" finding. Use `list.children` (the
  component itself puts the ref on the outer `<li>`). Print the target's own geometry (or wrap
  `IntersectionObserver` via `add_init_script` and log `intersectionRect`/`rootBounds`) before believing a
  "defect" from a hand-rolled overlap formula.
- **Comment gate (422) still stores the scores:** `PUT {status:testing, review_confidence, test_confidence}`
  returned `{"gate":"comment","reason":"you need to add a comment explaining your move ..."}` and the two score
  fields were persisted anyway. Post your own comment, then repeat the same PUT. See
  [[jengowork-todo-session-must-move-to-busy-first-review-needs-comment-after-busy-4789]].
- **Cold first load:** in the first browser of a Playwright process the comment list was often NOT scrolled to
  its end (task 1000's autoscroll effect fires before the markdown content has its height), so the newest
  comment sat inside the list's own scroll and the pin stayed on until the list was scrolled. Pre-existing,
  unrelated to the PR, and consistent with the "pin stays while an older comment is read" rule. Warm up once
  (load the task, wait 1.5 s, close) before a sweep, or sweep the list too.

## Sweep metrics that make "pin on/off" claims falsifiable
Per 25px host scroll step record: pin present, newest-comment overlap with (list clip intersect host above the
Save bar [+ pin height]), composer document-space Y (`top + scrollTop`, must not change = no scroll jump),
Post button bottom vs sticky-wrapper top at max scroll. "Both" = pin on and overlap >= threshold + margin;
"neither" = pin off and overlap ~ 0 above the bar. Expect an on/off pair at the same threshold (24px) in both
directions - no flapping.
