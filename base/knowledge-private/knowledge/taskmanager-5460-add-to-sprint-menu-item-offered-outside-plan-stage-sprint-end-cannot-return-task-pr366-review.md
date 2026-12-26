# TaskManager 5460 - "Add to current sprint" menu item: offer it only for Plan-stage tasks (PR #366 review)

Date: 2026-10-14. Task 5460 (JengoWork board 3), PR <github-org>/taskmanager #366, merged c1cb62a. Review verdict: approved after a direct fix; review_confidence 74 / test_confidence 66 (parked in `review` by the 80 threshold hold).

## What the PR did
`TaskDetailPanel` quick-menu ("...") gets "Add to <sprint>" when `api.sprints(boardId)` has a status `active` sprint; click calls `api.assignToSprint` and shows an "Added to <sprint>" notice. Frontend only, EN + NL strings. No tests, no browser evidence in the PR.

## The defect found (and fixed in the review)
The item was shown for EVERY task. Server `SprintsController.AssignItem` only enforces "Plan-stage lane" for a sprint in `planning`; for an `active` sprint it just sets `WorkItem.SprintId` for any lane. But `SprintLifecycleService.EndAsync` returns every assigned task that is not acceptance-or-beyond to `planned` through the real gate cascade. A draft/soon task added mid-sprint fails the Definition of Ready on that move (live probe: draft + soon task assigned to an active sprint -> End answered `finished:false`, failed[] with `definition_of_ready`, sprint stayed `active`; the timebox sweep would retry forever). The Sprints screen avoids this by only listing `stage === 'Plan'` lanes as candidates; the new entry point silently bypassed that rule.
Fix: `canAddToSprint = activeSprint != null && currentLane?.stage === 'Plan'` (the panel already holds the live lane list). 6 vitest cases added; the outside-Plan case fails without the gate.

## Reusable lessons
- A NEW UI entry point onto an existing server action inherits none of the old entry point's client-side filters. Diff the new entry's availability rule against the old screen's candidate filter (here `SprintsView` backlog = `stage === 'Plan'`), not just the endpoint contract.
- The server accepts what the UI must not offer: `AssignItem` on an active sprint has no lane check. Defence-in-depth would be a server-side guard (Plan-stage only, 400 otherwise) - left as a follow-up note, humans only can call it (agents get 403).
- `TaskDetail`/`WorkItem` DTOs carry NO sprint id, so a panel cannot tell "already in the sprint" without another call (`api.sprintTasks`). Left as a harmless idempotent repeat.
- Adding a new `api.*` call inside a panel's load effect means every test file that mocks `api` partially needs the new method in its mock (here `sprints` + `assignToSprint`), otherwise `api.sprints` is undefined and the TypeError lands in the loader's `catch { onMissing?.() }`.
- Quick local verification recipe (worked again): `npx vite build` writes the frontend into `TaskManager.Api/wwwroot`; `dotnet build`; start with `ASPNETCORE_ENVIRONMENT=Development`, `ASPNETCORE_URLS=http://<ip-address>:<port>`, `ConnectionStrings__Default=Data Source=<scratch>.db` (dev user `the owner` signs in via GET /api/auth/login); capture the PID from `Start-Process -PassThru` and stop only that PID. Seeding: create tasks past draft with `value, effort, urgency, intentConfidence` in the create payload or the scores gate answers 422; tasks cannot be created in `done`.
- Baseline red test on develop: `TaskDetailPanel.test.tsx` "the pinned header holds the title and the phase/lane badge and nothing else" expects header children `[textarea, a]` but gets `[div, a]` since #354's title row - fails on clean develop too, not part of this PR. Check before blaming a PR.
- `GET /api/approvals` answers 403 on a vault-less scratch instance (console noise, unrelated).

## Confidence hold
review_confidence 74 < 80: the server parks the task in `review` ("[CONFIDENCE] ... parked for human approval"), a status PUT to `testing` answers HTTP 200 with an `err` body. Do not inflate the score to get past it; the human approves in the task panel.

## Open (not blocking, named in the task comment)
Card-menu entry point (description says card menu OR detail bar), shared action component for task 5441, server-side stage guard, no deployed-site check yet.

Related: [[taskmanager-5262-planning-exit-gate-pr313-merged-lane-name-gate-hits-all-79-live-boards-zero-sprints]], [[taskmanager-sprints-4012-sibling-4029-comment-thread-holds-the-decision]]
