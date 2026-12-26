---
title: TaskManager 5374 - a merged fix bounced testing -> todo by the confidence monitor because three sessions re-verified without a browser; own live run + honest re-score ended the loop
source: JengoWork task 5374 (board 3), TODO dispatch 2026-10-16, no code (PR #321 merged 3e3acae on 2026-10-13)
type: pattern
date_integrated: 2026-10-16
tags: [taskmanager, jengowork, confidence-monitor, 5275, 5522, testing, todo-loop, playwright, scratch-instance, status-transitions]
relevance_to_jengo: Second kind of monitor bounce (the first, 5121, is human-gated work); here nothing was missing except a first-hand live check, and the cheapest correct move was to do it and re-score rather than shrug or inflate.
---

# What happened

PR #321 (editor keeps the lane it was opened on) merged 2026-10-13. Four later sessions only re-read it and re-ran unit tests, each writing
"I did not run the live UI" and scoring implementation_confidence 80 -> 76. At 76 the cross-stage monitor (task 5275) sent the task
`testing -> todo` ("implementation_confidence dropped to 76 < threshold 80"), which dispatched yet another TODO session. The intent hold
(60 < 80) had been approved by the owner; his approval comment says the monitor "only judges a changed score again" (task 5522), so the score is
the one lever left.

# What ended the loop

1. Not a no-op, not a bigger number: the stated reason for 76 was "only re-verified, no browser run". That is something an agent can fix.
   Ran the full frontend suite (1002/1002) and a real Chromium run on a scratch instance of current develop (15/15), then re-scored
   76 -> 84 with the remaining unknowns written as separate lines (Schedule buttons and a DoR-clearing Planned move not run live; reporter's
   screen and end state are intent, already approved).
2. Check what shipped AFTER the merge in the same files: `git log <merge>..origin/develop -- <files>` showed PR #364 (task 5449) extending the
   fix to the workflow-action path. Good sign, and worth one line in the comment.
3. Status path on board 3 from `todo`: `testing` and `review` are both refused (HTTP 403 "not in the allowed transitions"). What worked:
   PUT score while at todo (stored; the server answers with an automatic `[CONFIDENCE] ... auto-advance to 'review' is blocked by the
   allowed_transition gate` comment - harmless) -> comment -> `busy` -> one short comment AFTER busy -> `{implementation_confidence, status: review}`.
   Do `busy` first next time; it saves two refused PUTs. See [[jengowork-todo-session-must-move-to-busy-first-review-needs-comment-after-busy-4789]].

# Live-check facts for the TaskManager editor (frontend, current develop)

- Scratch API: `ConnectionStrings__Default=Data Source=C:/temp/<id>/scratch.db`, `ASPNETCORE_URLS=http://<ip-address>:<port>`, DLL started with
  `Start-Process -PassThru`, PID files, kill only those PIDs. Build with `dotnet build -c Debug --no-incremental` (15 s). Vite: a throwaway
  `vite.verify<id>.config.ts` with `mergeConfig(base, {server:{port, strictPort:true, proxy:{'/api': {target:'http://<ip-address>:<apiport>'}}}})`,
  deleted afterwards. In Development every call is already authenticated: `GET /api/auth/login` returns 404 over HTTP but the board and item
  POSTs work, and the browser is logged in as `the owner`.
- Seed through the API, no sqlite: `POST /api/boards {name}` (25 lanes, `draft` has id = first), `POST /api/items {boardId, swimlaneId, title}`.
  Creating into `draft` is ungated.
- Selectors: the board opens on the "Needs human attention" home view - click "switch to full view" first. Editor: `.task-editor-header`,
  `.task-editor-title` (lane name), `.task-editor-lanelist .card.active`, `.task-editor-empty` (the empty-lane message). The task title is a
  `textarea.modal-title` (value, not inner text). Move-to buttons: `.quick-transitions button.transition`. The Swimlane dropdown is the first
  `select` inside `<details class="task-detail-scores-section">` - collapsed per task, click `.task-detail-scores-summary` before
  `select_option(label='Draft · ready')` (options read "<Phase> · <lane>"). Moving into `planned` shows the Definition-of-Ready dialog for a
  task without description and quote, so use `ready` / `prioritization backlog` as dropdown targets.

Related: [[taskmanager-confidence-monitor-bounces-human-gated-task-testing-to-todo-5121]],
[[taskmanager-5374-editor-lane-fixed-at-open-empty-lane-pane-pr321-and-advance-hold-blocks-busy-to-review]],
[[taskmanager-5509-review-of-no-pr-duplicate-of-5374-develop-live-bundle-mutation-browser-and-three-session-traps]].
