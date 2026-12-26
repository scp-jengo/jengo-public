---
title: TaskManager 5441 - merged task bounced testing -> todo by the confidence monitor on score 78: when the doubts were evidence gaps, close them on current develop and rescore; check "is it live" without a login
source: JengoWork task 5441 (Plan lane sprint shortcut), TODO dispatch 2026-10-15, PR #384 already merged (1202df6)
type: pattern
date_integrated: 2026-10-15
tags: [taskmanager, jengowork, confidence-monitor, 5275, merged-pr, verification, deploy-check, status-transitions]
relevance_to_jengo: A merged task re-queued as TODO purely because implementation_confidence < 80 is not always a "human gate remains" case (see the 5121 note); here the low score came from evidence gaps an agent can close.
---

# What happened

PR #384 (conflict-resolved copy of #380) was merged and approved; the task sat in `testing` with implementation_confidence 78,
held back by three things the implementer had written down: backend suite could not run (develop did not compile, task 5588),
no browser look after the merge, not seen on the deployed site. The monitor (task 5275) sent it to `todo` ("dropped to 78 < 80").
No new PR was needed, and no human gate was involved - unlike [[taskmanager-confidence-monitor-bounces-human-gated-task-testing-to-todo-5121]].

# What worked

1. Do not silent-exit ("already merged"): the score is still 78 and the monitor will fire again. Ask which of the doubts that set
   the score are *evidence gaps* (cheap to close now) and which are *real open scope* (keep the score down, say so).
2. Re-verify on **current develop**, in a fresh worktree off `origin/develop`: panel vitest 153/153, `tsc -b` clean, backend
   `--filter "FullyQualifiedName~Sprint|FullyQualifiedName~TasksController"` 93/93, and the task's own
   `scripts/verify-5441-sprint-cta.py` in real Chromium 23/23 against a scratch backend built from that develop. Develop had
   meanwhile turned green (5616/#415, #424), which is exactly what removed the "suite could not run" doubt.
3. Rescore with an explicit `78% -> 84%`, and keep the open items as their own lines: the Plan button that the conflict merge
   dropped (still missing on develop - own task 5590, not folded in), no logged-in click-through on the live site, and a
   spec phrase read one way ("filtered to show this task" = open that sprint).

# Is it live? (no login needed)

* `GET https://<site>/api/version` -> `{"version":"556","sha":"4412a40..."}`; then `git merge-base --is-ancestor <merge-sha> <live-sha>`
  tells you whether the merge is in the deployed build.
* Fetch `/` -> the `assets/index-*.js` name -> grep the bundle for the new i18n strings ("Remove from sprint", "Not in any sprint").
* With the agent API key, `GET /api/tasks/<id>` shows whether the new DTO field (`sprintId`) is served by the live backend.
  All read-only; the mutating flows stay in the scratch instance.

# Scratch-instance gotcha

Start the Api with **WorkingDirectory = TaskManager.Api** (content root), not the repo root: from the repo root `GET /` returns
404 on `/index.html` because `wwwroot` (vite `outDir ../TaskManager.Api/wwwroot`) is resolved against the content root. Launch with
PowerShell `Start-Process -PassThru`, keep the PID, kill that PID only.

# Status-transition facts (re-confirmed)

* From `todo` AND from `busy`, a move straight to `testing` is HTTP 403 "not in the allowed transitions configured for this lane".
  A merged-PR task with nothing left therefore goes `todo -> busy -> review` and the REVIEW dispatch passes it to `testing`.
* `busy -> review` needs a comment posted *after* the busy move (422 gate `comment`, "a comment written by someone else does not
  count"); the earlier re-verification comment did not satisfy it. Post a one-line "moving to review because ..." comment first.
* A rejected status PUT can still persist the other payload fields (here a 403 PUT with the score); re-GET before trusting.

# Connections

[[taskmanager-confidence-monitor-bounces-human-gated-task-testing-to-todo-5121]],
[[taskmanager-develop-semantic-merge-breaks-stray-marker-test-file-cp1252-repair-pr-retarget-merge-5441]],
[[watchdog-confidence-monitor-review-to-todo-bounce-while-remaining-work-is-human-gated-4490]]
