---
title: A post-deploy ops script shipped with fictional API routes - only a dry-run against production (and a real local instance) exposes it, unit tests never touch the script (task 5510 / PR #371)
source: JengoWork task 5510 review round, <github-org>/taskmanager PR #371, 2026-10-14
type: pattern
date_integrated: 2026-10-14
tags: [taskmanager, review, post-deploy-script, dry-run, spa-fallback, board-3, ready-lane, phasename, 5510, 5533]
relevance_to_jengo: every "configure board N" / backfill script that rides a PR is untested code by construction - the PR's xUnit suite proves the service route, not the script. Review it by RUNNING it (dry-run is read-only) and by checking each URL it calls against the controllers.
---

# What happened

PR #371 (task 5510: "draft ready" must hand every task on to "prioritization backlog" on board 3) shipped two things: a PhaseName route in `ReadyLaneAutoAdvanceService` (8 new tests, green) and `scripts/configure_board3_draft_handover.py` (lane typing + backfill of tasks stuck in "draft ready"). The script's backfill called `GET /api/boards/{id}/tasks?status_id=..&page=..` and `PUT /api/v2/tasks/{id}/status`. Neither exists. The real routes are `GET /api/boards/{id}/items` (WorkItemsController) and `POST /api/items/{id}/transition` (TasksController, body `{toSwimlaneId}`).

# Why nothing caught it

- The script has no tests; the PR's tests exercise only the C# route.
- tasks.a client project.com answers an unknown `GET /api/...` path with the SPA shell (HTTP 200, `text/html`), so the failure is not a 404 but `json.JSONDecodeError: Expecting value: line 1 column 1` inside the script's `call()` helper - after step 1 already printed fine. On `--execute` it would have configured both lanes and then crashed before moving a single task (a half-done state; the backfill is exactly what the owner's "Done when" lists).
- The sibling script from task 5533 (`configure_board3_schedule_handover.py`) already used the right routes; the new script was written from memory of a ClickUp-v2-shaped API instead of copying it.

# How the review found and proved it

1. Read the script, then grep every URL it calls in `TaskManager.Api/Controllers` - two had no route.
2. Ran the PR's script in its default dry-run against production (read-only GETs only): crashed at the backfill. That is the whole evidence in one command.
3. Fixed the two calls (small, mechanical), re-ran the dry-run on production: 2 lane changes + the 3 tasks sitting in "draft ready" listed.
4. Ran the real script over real HTTP against a local instance: `ASPNETCORE_ENVIRONMENT=Development`, `Auth__DevUser=<name>`, scratch `ConnectionStrings__Default`, isolated port, PID captured and killed by PID. The dev user is not admin, so `POST /api/apikeys` only mints a key scoped to a board it created: create the board and lanes first (log in with `curl -c jar /api/auth/login`), then mint `{"asAgent":true,"scopeBoardId":N,"scopeLevel":"full"}`. Dry-run, `--execute`, second `--execute` ("already set", 0 moved) all behaved; a task moved into "draft ready" with `POST /api/items/{id}/transition` landed in "prioritization backlog" and the audit row read "ready lane 'draft ready' - auto-advanced to next phase's backlog (task 5397)". (`POST /api/items/{id}/move` with the scoped key returned 403 - key-scope behavior, not related.)

# Live-board facts worth keeping (2026-10-14)

- Board 3 now HAS phase rows (`GET /api/boards/3/phases`: Prioritize id 1 sort 10, Schedule id 2 sort 20) and lanes 1629 "prioritized" / 1635 "schedule backlog" are typed with PhaseId 1/2. The older note (`taskmanager-ready-lane-hop-needs-phase-rows-lane-api-writes-only-phasename-board3-inert-5533.md`) says there were none: someone typed them after PR #359 (a different 5533 mechanism: score-complete sweep in `ConfidenceAutomationService`, merged 0a81a6c) went in. Draft lane 1634 has no PhaseId, so its hop needs the PhaseName route; hop resolution only groups lanes by PhaseName, so the mixed PhaseId/PhaseName state is fine (Draft rank 1 < Prioritize rank 2 = lane 1627).
- The hop is a raw system move in `TransitionEventService` (no score/gate checks), recorded as its own audited transition.
- PR #345 (older 5533 approach) is still open and carries a near-identical copy of the PhaseName route; whoever merges develop into it should keep develop's `ReadyLaneAutoAdvanceService.cs`.

# Reuse

When a PR contains an ops/deploy script: (a) grep each URL against the controllers, (b) run its dry-run against the real target before approving, (c) if the check needs writes, run it against a local instance rather than skipping it. Same family as [[spa-catchall-masks-backend-path-as-fake-200-869et0er6]] (SPA fallback turns a wrong path into a non-error) and [[taskmanager-ready-lane-hop-needs-phase-rows-lane-api-writes-only-phasename-board3-inert-5533]].
