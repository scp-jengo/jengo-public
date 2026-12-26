---
title: TaskManager 4823 re-dispatch after a confidence bounce - prove a stacked PR's merge-after-squash with a simulation, test the admin-only template apply with an unscoped key, run MCP tools against the real API
source: JengoWork task 4823 (board 3), TODO dispatch 2026-10-18, PR <github-org>/taskmanager#496 (stacked on #437 = task 4822)
type: pattern
date_integrated: 2026-10-18
tags: [taskmanager, projects, stacked-pr, squash-merge, merge-simulation, household-template, admin-override, api-key, mcp, e2e, confidence-monitor, playwright]
relevance_to_jengo: a score held at 72 by two named doubts is not a number to defend or inflate - both doubts were checkable in minutes, and checking them is what moved the score
---

# Situation

PR #496 (Projects phase 3) was finished, reviewed (one blocker found and fixed), and the review -> todo bounce by the cross-stage monitor (task 5275) re-dispatched it as TODO. The 72 was held down by two stated doubts: (1) how the branch merges once the parent PR #437 lands, (2) "Household apply never tried on live-shaped data". The parent was in `feedback` (human review of 2.8k lines of access code), so nothing could be merged this session. Nothing needed rebuilding: worktree clean, in sync, 0 behind develop. See [[taskmanager-approved-hold-returns-task-to-todo-hop-todo-busy-review-lands-4969]] and [[taskmanager-4823-projects-phase3-adopted-dead-session-stacked-pr496-baseline-set-diff-plain-household-template-legacy-folders-hole]].

# 1. Merge-after-squash of a stacked PR: simulate it, do not guess

This repo squash-merges. A child branch that contains the parent's individual commits then merges against a develop that holds ONE squash commit of the same changes.
- `git worktree add --detach <path> origin/develop` -> `git merge --squash <parent head>` -> resolve (here only AGENT_PROGRESS.md) -> commit = "develop after the parent merged".
- `git merge-tree --write-tree --name-only <that commit> <child head>` lists what will conflict. Result: AGENT_PROGRESS.md, `ProjectAccess.cs`, `ProjectEntities.cs` - both sides add lines NEXT TO each other (parent's audit constants vs the child's two extra constants).
- Prove it is mechanical: do the merge, `git checkout --theirs` on the two code files (diff3 base section dropped for AGENT_PROGRESS), commit, then `git diff --stat <child head> HEAD` -> only AGENT_PROGRESS.md differs. The resolved tree equals the tree that was already built and tested, so no new verification is needed after the real merge beyond re-running the new tests.
- Also `git merge-tree` the PARENT against current develop: its only conflict was AGENT_PROGRESS.md (trivial), so the parent's own "CONFLICTING" badge does not mean real work.
- Remove the throwaway worktree afterwards.

# 2. Applying a plain template to a software board needs the ADMIN role (and the dev sign-in has none)

- `POST /api/swimlane-templates/{id}/apply` on a default 25-lane software board answers 403 "would remove the scheduling transition graph lane(s) ... requires an admin override" unless `IamAuthorization.MayOverrideDataGates` (= `IsAdmin && !IsAgentUser`). The Development bypass sign-in (`Auth:DevUser`) carries NO role claim, so it is not admin - an xUnit test with `admin: true` passes while the same call from a scratch browser session is refused. That refusal is correct and is what the owner (an admin in IAM) does not hit on board 84; the docs now say "admin" and why.
- Getting an admin-equivalent caller on a scratch build without code changes: an UNSCOPED personal API key acts as admin (`IsAdmin` includes the transport-level `IsAgent`), but `POST /api/apikeys` refuses a non-admin an unscoped key. Insert one with python `sqlite3`: `ApiKeys(UserId, CreatedByUserId, Name, TokenHash = SHA256 hex UPPERCASE of the full token, Prefix = token[:10], CreatedUtc)`, token `tm_<32 hex>`, header `Authorization: <token>` (no Bearer). Never do this on a real database.
- Result on the applied board: lanes To Do / Doing / done (the old lower-case lane keeps its name) / Later, all kind `none`, nothing automated, not agent-monitored; a task added from the 390 px UI and walked through every lane with the quick-move buttons, no dialog, no page error. Added as section E of `scripts/verify-4823-household.py` (env `VERIFY_ADMIN_KEY`).
- At 390 px an EMPTY board folds all four lanes into slim bars; the first task needs a tap on "To Do" (`.lane-collapsed-name`) before "Add task" exists. A script that clicks "Add task" straight away times out on an empty board.

# 3. MCP tool tests use a fake API: run the tools once against the real one

`mcp-server/test/*.test.mjs` pin routes and bodies against a fake HTTP server written by the same author, so a route/body mismatch with the real controllers would pass 147/147. A 60-line throwaway script closed it: spawn `index.js` over stdio (`StdioClientTransport`, env `TASKMANAGER_BASE_URL` + `TASKMANAGER_API_KEY`), import the SDK from the worktree's `node_modules` by `file:///C:/.../dist/esm/client/index.js` (the script lives outside the repo), call every tool in sequence against the scratch server, and assert on `structuredContent`. 22/22: all 15 project tools plus `search_tasks project_ids` (shared board's task once; unknown Project -> nothing), archive refused without `confirm`, no invite/role/revoke/share tool. Reuse this for any new MCP tool family before trusting mock-only tests.

# 4. Scratch-instance reminders (same as the 5374 note)

`ConnectionStrings__Default`, `ASPNETCORE_URLS`, `ASPNETCORE_ENVIRONMENT=Development`, `Confidence__CheckIntervalSeconds=3600`, `Start-Process -PassThru` + PID file, kill only that PID. `dotnet test --no-build` while another process rebuilds the same bin breaks; run the build first, then the full suite in the background, and do not rebuild until it ends. A `( ... ) &` subshell inside `run_in_background` dies with the tool call (empty output files) - give `run_in_background` the real command instead.

# Reuse

Before re-scoring a task that was bounced at a number below threshold: list the doubts the previous comment named, check which are verifiable now, verify them first-hand, then re-score on the evidence and say which doubts are gone and which remain (the human steps and the unmerged parent stay as separate lines).
