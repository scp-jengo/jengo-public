---
title: TaskManager review stage (5269 / PR #305) - negative tests masked by gate order, deploy-first is opt-in, release deploy left the live site at 500.30
source: JengoWork task 5269 review session 2026-10-12 (merged PR #305, merge commit 6cf3b6b)
type: discovery
date_integrated: 2026-10-12
tags: [taskmanager, review, workflow-gates, verification, deploy, outage]
relevance_to_jengo: how to prove a "this move must be refused" claim on TaskManager boards, and what the review-pass path really enforces
---

# What was reviewed
PR #305 (GKPQ0H increment 4, already merged to develop) carried the 5269 slice: stage-named
`back_to_todo` review-failure loop, `GET /api/items/{id}/dod-state` + a read-only DoD checklist in
the task detail panel for review lanes, and the v2.2 template (lane `deployment` between review and
testing; review one-clicks = feedback / todo / deployment). Verified from a fresh worktree at the
merge commit: 169 targeted tests, full suite 1451/1454 (3 = known WorkflowPolicyEngine trio, 5335),
a scratch API on its own SQLite file + port (dev login via GET /api/auth/login, agent user + `tm_`
key seeded straight into the DB), and a Playwright check of the checklist.

# Pitfall 1 - a refusal can be the WRONG gate (negative-test masking)
My first "review -> testing is refused" check passed, but the 422 was the **comment gate**
(entering/leaving a review lane needs the mover's own comment) and later the
**review_confidence score gate** - not the transition rule under test. Gates run in sequence, one
blocks at a time. Rule: for every "X must be refused" assertion, satisfy ALL other gates first
(own comment posted, scores set, right actor) and assert on the `gate` name / error text in the
refusal body, not just on "status >= 400". Re-running with the comment present showed the real
answer: a human admin moved review -> testing with 200.

# Pitfall 2 - "not directly to testing" is enforced for AGENTS and only on opted-in boards
- Humans bypass `AllowedTransitions` entirely (task 4364); only agents are restricted. A v2.2
  board's per-lane list for review still contains BOTH `deployment` and `testing`
  (`DefaultBoardFactory.ExecutionAllowedTransitions`), so an agent can go review -> testing.
- What actually forces deploy-first is the 4767 deploy-verified gate, active only when
  `Board.VersionUrl` is set: agent review -> testing then gets 422 `deploy_verified`
  ("move the task to the deployment lane first"). Confirmed live both ways.
- Setting the version URL via `PUT /api/boards/{id}/deploy-verification` needs an admin IAM role;
  the Development DevUser has none (403) - write `Boards.VersionUrl` in the scratch DB instead.

# Pitfall 3 - DoD rows are machine-checkable only
`DodCheckTypes` is a closed vocabulary (merged version, review/test confidence, human acceptance,
description). A human-judged rule such as "coding standards" (the spec's board-configurable DoD
extension) cannot be added or ticked; the checklist is read-only and advisory. `GET dod-state` has
no automated test (verified live instead: counts, 404 unknown item, 401 anonymous).

# Scratch-instance recipe that worked (no live data touched)
`ASPNETCORE_ENVIRONMENT=Development`, `ASPNETCORE_URLS=http://<ip-address>:<port>`,
`ConnectionStrings__Default=Data Source=<scratch.db>`, start with Start-Process and keep the PID,
kill only that PID. Seeding a WorkItem by SQL needs every NOT NULL column (PlacementVersion etc.):
read `PRAGMA table_info(WorkItems)` and fill the rest. Pick seeded rows by PublicId, never by
title - an earlier run's row with the same title sits on another board and its lane id is foreign.
Git Bash rewrites a leading `/task/...` argv into `C:/Program Files/Git/task/...`: set
`MSYS_NO_PATHCONV=1` or build URLs inside Python.

# Release deploy outage observed during the review (2026-10-12)
Main moved to 31d8998 ("Release: GKPQ0H increments 3-8") at 12:59. The build agent ran tests
(1516 pass), built `deploy.zip` (111 MB, 13:05:39) and recorded `deploy = failed` at 13:10 with no
deploy log; from ~13:05 `tasks.a client project.com` answered HTTP 500.30 (ASP.NET Core app failed to
start) on every API call and JengoAGI's JengoWorkMonitor logged 500s. The live app had answered
normally at 13:05. Probable cause = half-finished upload/swap on <server-ip> (the known
`MaxStartups`/long-upload failure shape), NOT confirmed - no server-side log was read. Nothing was
restarted or redeployed by the reviewer (deploys need the owner's go); the WhatsApp bridge had no
active session, so the alert could not be sent. While the API is down no agent can post verdicts or
move statuses: poll, do not guess.

Related: [[taskmanager-release-runbook-develop-to-main-plus-buildagent-ssh-maxstartups-redeploy-3757]],
[[taskmanager-selfheal-ordering-incident-1434]] (the other way a release can brick the live DB).
