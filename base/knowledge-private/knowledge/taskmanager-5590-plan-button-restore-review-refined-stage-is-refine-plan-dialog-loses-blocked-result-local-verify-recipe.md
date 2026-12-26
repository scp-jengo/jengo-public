---
title: TaskManager 5590 - restored Plan button reviewed; real Refined lane has stage Refine, the plan dialog loses a refused result, and how to verify TaskManager locally
source: task 5590 (TaskManager, JengoWork board 3), PR #458 review session, 2026-10-16
type: pattern
date_integrated: 2026-10-16
tags: [taskmanager, review-verification, sprint, quotation, plan-dialog, local-verify, dev-bypass]
relevance_to_jengo: a "restore a dropped button" PR can be green on unit tests and still sit on a flow the server refuses; the real-lane data and a real browser run show what a mocked fixture hides.
---

# TaskManager 5590 - Plan button restore (PR #458, merged c12b30f, task to testing)

## What the PR did
PR #384 (task 5441) replaced the sprint row from PR #382 (task 4489) and dropped the "Plan into a sprint..."
button; `planOpen` + `PlanSprintDialog` stayed but nothing opened it. PR #458 widened the row condition in
`TaskDetailPanel.tsx` to `currentLane?.stage === 'Plan' || isPlannable(currentLane)` and re-added the button
(`data-testid="task-sprint-plan"`) after the 5441 badge + Add/Remove shortcut. 2 files, +84/-2, 4 new tests.

## Findings worth keeping
1. **Real lane stages differ from the test fixture.** A fresh board has `refined` = stage `Refine`,
   `quotation backlog`/`quotation approval` = stage `Quotation`, `planned` = `Plan`. The PR's Refined test models
   the lane as stage `Plan`, so it would pass even without the `|| isPlannable(...)` widening; only the
   Quotation Approval test exercises that disjunct. Probe `GET /api/boards/{id}/swimlanes` for real stage
   values before trusting a lane fixture.
2. **Refined cannot be planned on a quotation-enabled board** (the default since task 5539): the plan call
   returns 200 with `outcome: "blocked"`, reason `refined cannot move directly to planned (quote before
   planning)`. From Quotation Approval it works once the task has a description and a quoted cost (DoR gate).
   With the quotation step off, Refined plans directly.
3. **The task-detail plan dialog loses that refusal.** `onPlanned` does `setDetailRefresh(n => n + 1)`; the
   detail reloads, the dialog re-mounts (MutationObserver counted 2 mounts for one click) and the `result`
   state set after `await onPlanned(r)` is gone, so the user sees the form reset and no reason. Identical
   wiring to commit 033865f, so it pre-dates the restore. Follow-up: task 5686.
4. After a successful plan the panel auto-advances to the next task in the same lane ("1 of N"): a browser
   check that re-reads the badge on the same panel sees the NEXT task, not the one just planned. Re-open the
   task by URL before asserting.

## Local TaskManager verification recipe (all measured this session)
- `npm run build` in `frontend/` writes into `TaskManager.Api/wwwroot`; `dotnet build TaskManager.Api -c Debug`.
- Start from **inside `TaskManager.Api/`** (`dotnet bin/Debug/net10.0/TaskManager.Api.dll`) with
  `ASPNETCORE_ENVIRONMENT=Development`, `ASPNETCORE_URLS=http://<ip-address>:<port>`,
  `ConnectionStrings__Default="Data Source=C:/temp/x.db"`. Started from the repo root the content root is
  wrong, `appsettings.Development.json` (the `Auth:DevUser` bypass) is not read and every call 302s to the
  real OIDC authority (`redirect_uri is not valid`).
- `GET /api/auth/login` signs in the dev user (no roles). `POST /api/items` needs `value`, `effort`,
  `urgency`, `intentConfidence` (else 422 scores gate). `PUT /api/boards/{id}/quotation` is admin-only (403
  for the dev user): flip `Boards.QuotationEnabled=0` in the scratch SQLite DB and restart; the startup
  self-heal (`QuotationTransitionGraph.ReconcileAllBoardsAsync`) then drops the quotation fences.
- Kill only your own server PID (`netstat -ano | grep :<port>`), never by image name.

## Reuse
Before approving a UI restore of a dropped control: (a) probe the real lane/stage data, (b) click the control
in a real browser against a board in each relevant configuration (quotation on / off), (c) read the API
response body of the action, not only the HTTP status - a 200 can carry `blocked`.
