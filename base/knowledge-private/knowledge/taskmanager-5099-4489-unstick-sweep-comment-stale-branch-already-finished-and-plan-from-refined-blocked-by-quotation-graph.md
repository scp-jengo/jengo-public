---
title: TaskManager 5099 (epic UI) + 4489 (sprint UI) - an unstick-sweep comment can be stale (the branch was already finished), and "Plan from Refined" is refused by the quotation graph
source: JengoWork tasks 5099 and 4489 (board 3), TODO dispatches 2026-10-13 after "Unstick-sweep 13-10" resets
type: pattern
date_integrated: 2026-10-13
tags: [taskmanager, unstick-sweep, stale-diagnosis, adopt-branch, sprint, quotation-graph, advance-hold]
relevance_to_jengo: any task reset to todo by the unstick sweep; any test that drives Plan / sprint flows on a default v2.2 board
---

# 1. The sweep's diagnosis can be older than the branch

Task 5099 got "Draft PR #292 contains only a 5-line plan stub" from the unstick sweep. The branch actually held a finished 35-file epic UI (portfolio, drilldown, board epic filter, saved views, 21-check Playwright script) pushed hours earlier; only the PR body (WIP) and the JengoWork status (never moved) were stale. Check `git log origin/develop..HEAD --stat` and `AGENT_PROGRESS.md` on the branch before believing "only a stub". Real work left: merge develop (9 behind, 2 conflicts + one duplicate `epicId` on the WorkItem type that both sides had added - tsc caught it, git did not), re-verify, rewrite the PR body, `gh pr ready`, comment, status. Same shape on 4489: "UI looks unfinished" - the UI, tests and backend were all there, only unverified.

# 2. Plan from Refined is refused on boards with the quotation graph

On the default v2.2 board a task in `refined` cannot go straight to `planned` ([quotation-graph] refined -> quotation backlog is the only forward step, task 5257). The 4489 Plan action therefore works from `quotation approval` (the UI lists "Refined, or Quotation Approval"); a Refined task shows the policy reason in the Plan dialog instead of moving. A browser test must seed: create in refined, set `quoted_cost` through the v2 PUT (`/api/items/{id}` PUT needs a title), move refined -> quotation backlog -> quotation approval, then Plan. The Start-sprint confirmation is a `.modal` without `role=dialog`; the Plan dialog stays open with a result and a Close button after submit.

# 3. Browser-check mechanics worth reusing

Scratch API: `ASPNETCORE_ENVIRONMENT=Development`, `ConnectionStrings__Default=Data Source=<scratch.db>`, `dotnet run --no-build --urls http://<ip-address>:<port>` started with PowerShell `Start-Process -PassThru`, PID saved, killed as the PID tree only; the SPA comes from `npm run build` into `TaskManager.Api/wwwroot` (git-ignored); sign in with `GET /api/auth/login?returnUrl=/` (DevUser cookie). A reset script that kills the PID tree, deletes the DB and restarts makes reruns clean (a used DB breaks seeded-id assumptions).

# 4. Status mechanics (again)

Both tasks needed `todo -> busy`, comment, then `review`; 5099 at confidence 82 passed (>= 80), 4489 at honest 78 was parked by the advance hold at `busy`. See [[taskmanager-advance-hold-5265-403s-agent-forward-move-review-loops-until-human-clears-watchdog-4454]].
