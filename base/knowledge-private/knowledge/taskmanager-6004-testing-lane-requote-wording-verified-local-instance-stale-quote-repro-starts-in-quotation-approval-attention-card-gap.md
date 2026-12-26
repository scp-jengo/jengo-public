---
name: taskmanager-6004-testing-lane-requote-wording-verified-local-instance-stale-quote-repro-starts-in-quotation-approval-attention-card-gap
description: How a testing-lane agent verified the plain-language re-quotation notice (task 6004, PR 554) on a local instance of the merge while the live site was behind develop - repro recipe, what the 45 reds are, and the card gap that stays
metadata:
  type: pattern
---

# Testing the stale-quote wording (task 6004, testing lane, 2026-10-21)

## Core claims
1. **The live test site can lag develop by days.** `GET /api/version` was v762 / 4a60e94 while PR 554 merged as 6bb67360 (develop v781); the build agent's 11:00Z run had failed at the frontend build (`SprintsView.tsx(757,246)` TS1117), so no deploy. `git merge-base --is-ancestor <merge> <live-sha>` answers it in one call. Verify on a local instance of the merge instead, and say plainly the live site was not exercised.
2. **Score and route.** Everything verified locally, upstream scores 85/82/80, but the shared test site was not exercised -> `PUT {"test_confidence":72}` with no status key, task stays in testing (rule C of jengo-agi `BuildTestingTaskPrompt`; acceptance needs the real env exercised). Same call as task 6073.
3. **Repro recipe (API, no seeding SQL needed):** detached worktree at the merge commit, `dotnet build --no-incremental`, `dotnet run --no-launch-profile --no-build` with `ASPNETCORE_ENVIRONMENT=Development`, `ASPNETCORE_URLS=http://<ip-address>:<port>`, `ConnectionStrings__Default=Data Source=<scratch>.db`. Dev cookie user (GET `/api/auth/login`, no redirect following) can: `POST /api/boards`, `POST /api/items` (scores value 5 / effort 3 / urgency 2 / intentConfidence 90 satisfy the gates in `quotation backlog`), `PUT /api/v2/task/{id} {quoted_cost}` (records quote v1), `POST /api/items/{id}/move` to `quotation approval`, then `PUT /api/v2/task/{id} {effort:5}` -> stale + `[QUOTATION]` comment.
4. **Order matters:** change effort while the task is in `quotation approval`. From `quotation backlog` a move to planned is refused earlier by the quotation graph (403 "cannot move directly to planned"), the has_quoted_cost gate (422, "New quote needed: ...") is never reached.
5. **UI:** `npx vite build` (skips tsc, ~85 s) writes `TaskManager.Api/wwwroot`; start the API after it. `node_modules` can be a junction to another worktree with the identical `package-lock.json` (remove with `cmd /c rmdir`, never `rm -rf`, so the target survives). Language: `PUT /api/auth/language` plus `localStorage['taskmanager.language']`. The quote line sits behind the collapsed scores row ("V5 E5 U2").

## Findings worth keeping
- Full backend suite on the merge: 3135 pass / 45 fail (SprintLifecycle 11, TerminalWorkflow 8, SprintManagement 6, TestingAcceptanceSeparation 4, PlanBlockedLane 4, ...) = the known develop baseline, none with "quote" in the name. TaskDetailPanel.test.tsx: 6 red lane-action tests unrelated to quotes (reviewer saw 5).
- Refusal text a human sees on the Needs human attention card after pressing Approve quote: "Definition of Ready not met for lane 'planned' - missing: New quote needed: ..." (the `missing` entry starts with the new label, the toast has the DoR prefix).
- Gap that stays (not in PR 554, flagged by implementer and reviewer, no task): the card for a stale quote still reads "Quoted: EUR x. Approve the quote to move to Planning." with Approve as the main button; the reason only shows after clicking. The Dutch panel line embeds the server's English `reasonText`.
- Browser console 403s on `/api/approvals` are the non-admin dev user, not the change.

## Cross-connections
- [[taskmanager-4687-testing-lane-four-eyes-agent-key-cannot-prove-two-person-flow-live-local-instance-of-deployed-sha-sqlite-seed]] (local-instance recipe, there at the live sha)
- [[taskmanager-5594-sprint-label-testing-lane-pass-live-sha-predates-fix-task-detail-sprint-row-plan-lane-only-inline-edit-swaps-row-markup]] (live sha predates the fix, same routing)
