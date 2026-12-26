---
title: TaskManager 4967 work profile page (PR #429) - adopted a dead session, local browser-check recipe, advance hold at 78
source: task 4967 TODO session 2026-10-16 (run-093ee031ffb5), <github-org>/taskmanager PR #429
type: pattern
date_integrated: 2026-10-16
tags: [taskmanager, playwright, local-verification, sqlite-seed, advance-hold, dead-session-adoption, person-work-query]
relevance_to_jengo: a repeatable way to see a TaskManager UI change in a real browser with seeded data, and what to do when the honest score lands under the advance-hold threshold
---

# What shipped

PR #429: derived work profile at `/team/{userId}` (boards + roles from 4966, work waiting on the person, owned work,
recent changes on their boards, role timeline; authority 4971 and meeting decisions 4969 say "Not available yet").
ONE shared query, `PersonWorkQuery` (no HTTP dependency, viewer reach passed as `PersonViewerScope`), so 4970
(My attention, sibling WIP with its own `MyAttention.cs`) can call it. `HumanViewController.WaitingKindOf` reuses
`ColumnOf`, so "waiting on a human" cannot drift from the Needs human attention view (a parity test seeds every lane
kind). A viewer with access to one board and no project access sees the board role and NOT the project role - that
is the intended cut, not a bug (my first browser assertion expected it and was wrong).

# Adopting the dead session

A first session (run-41e40c29f175) wrote ~1250 lines (backend, tests, page) and died: only the bootstrap commit was
pushed, `frontend/node_modules` was a half install (371 dirs, no `.bin`, so `vitest`/`tsc` "not recognized"), no
component test, no browser run. Live-vs-stale check that worked: last file mtime 13 min old, `tasklist | grep claude`
showed only this session's process, `git status --short` identical on re-check. Fix for the half install: foreground
`npm ci` (2 min), never a second concurrent install.

# Local browser check for TaskManager (works, ~5 min to set up)

1. `npx vite build` in `frontend/` writes the SPA into `TaskManager.Api/wwwroot` (gitignored).
2. Port 5230 is usually taken by another session. Start a private server:
   `ASPNETCORE_ENVIRONMENT=Development ConnectionStrings__Default="Data Source=C:/temp/<task>.db" ASPNETCORE_URLS=http://localhost:5767 dotnet run --no-launch-profile --no-build`
   (Development turns on the `Auth:DevUser` bypass = user "the owner", a NON-admin). Note the PID from
   `netstat -ano | grep LISTENING | grep :5767` and `taskkill //F //PID` only that one at the end.
3. The bypass signs in only after `GET /api/auth/login` (a 302 that sets the cookie). Calling `/api/auth/me` first
   returns an empty body and `r.json()` throws.
4. Seed: the app creates the schema on start. Insert a user with `IsAgent=1` and an `ApiKeys` row straight into the
   sqlite file (`TokenHash` = upper-case hex SHA256 of the `tm_...` token, `Prefix` = first 10 chars); that key acts
   as ADMIN over HTTP, so projects, boards, responsibilities and tasks are then created through the real API. Put a
   task into a gated lane with `update WorkItems set SwimlaneId=...` instead of walking the gates. Give the browser's
   dev user board access with `insert into BoardAccesses (BoardId,UserId,GrantedUtc,Level)` - `Level` is NOT NULL
   (`'full'`).
5. A failed seed run leaves rows behind (duplicate names). Make the script resumable or delete the db and restart.
6. Playwright (python, chromium under `C:\ms-playwright`) at 1280 and 390 px: check
   `documentElement.scrollWidth - clientWidth` for horizontal overflow. The only console error left was the existing
   403 on `/api/approvals` (non-admin dev user polling an admin endpoint) plus aborted fetches from `page.goto`.

# Advance hold at 78

Honest implementation_confidence 78 < 80: `PUT status=review` returns 403 "held for human approval ... (task 5265)",
and `todo -> review` is not an allowed lane move on board 3 anyway. What worked: PUT `{"implementation_confidence":78,
"status":"busy"}` (200, score echoed), then comment with the one-line ask first, then `needs input`. The score was not
raised to pass the gate. See [[taskmanager-5374-monitor-bounce-score-held-down-by-missing-own-browser-run-rerun-live-rescore-84-todo-busy-review-path]]
for the same lane path and [[taskmanager-5441-conflict-resolved-squash-dropped-sibling-plan-button-trigger-dialog-stays-review-to-testing-comment-gate]]
for the gate family.
