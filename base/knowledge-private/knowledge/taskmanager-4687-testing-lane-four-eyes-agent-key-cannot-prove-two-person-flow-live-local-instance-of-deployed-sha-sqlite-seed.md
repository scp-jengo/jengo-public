---
name: taskmanager-4687-testing-lane-four-eyes-agent-key-cannot-prove-two-person-flow-live-local-instance-of-deployed-sha-sqlite-seed
description: How a testing-lane agent verifies a two-person rule (worklog four-eyes, task 4687) when its own key is an agent user - local instance of the DEPLOYED sha, sqlite-seeded human admins, header-routed Playwright - plus the traps hit on the way
metadata:
  type: pattern
---

# Testing a two-person rule from an agent key (task 4687, testing lane, 2026-10-14)

## Core claims
1. **The vault `taskmanager` key is an agent user** (`/api/auth/me` -> `isAgent:true`, userId 2). It is admin at transport level but `canConfirmAndApprove:false`, and the four-eyes switch (`PUT /api/boards/{id}/four-eyes`) correctly 403s it (a live negative proof, side-effect free). So the live site can only be checked read-only (GET switch, `four-eyes-summary`, entry payload carries `preparedByUserIds`/`fourEyesUpheld`, UI bundle strings); the two-person flow needs a local instance. Do not write real worklog rows to production to "prove" it.
2. **Recipe that worked (about 15 min):** detached worktree at the live sha (`GET /api/version` -> `sha`; `git merge-base --is-ancestor <merge-commit> <live-sha>` shows the feature is deployed) -> `dotnet run --no-launch-profile` with `ASPNETCORE_ENVIRONMENT=Development`, `ASPNETCORE_URLS=http://<ip-address>:<port>`, `ConnectionStrings__Default=Data Source=<scratch>.db` -> after first boot seed with Python sqlite3: `Users(Subject,Email,Name,IamRoles,IsAgent,ProvisionedFromIam,IsActive,FirstSeenUtc,LastSeenUtc,Language)` and `ApiKeys(UserId,CreatedByUserId,Name,TokenHash,Prefix,CreatedUtc,Scopes)` where `TokenHash = SHA256(token).hexdigest().upper()`, token `tm_<32 hex>`, `Scopes='worklog:read,worklog:write'` for the non-admin member. The dev cookie user (userId 1, `the owner`) is NOT admin (`whoami.isAdmin:false`) and `POST /api/apikeys` as that cookie user is 403, so seed every key (including admin A) directly. Result: admin A, admin B, agent, scoped member in one DB.
3. **To serve the UI from that instance:** `npm ci` (about 6 min) + `npm run build` (about 1 min) writes `TaskManager.Api/wwwroot`; the running API only picks up a wwwroot that existed at startup, so restart it afterwards (kill only the recorded PIDs: `dotnet run` and its child `TaskManager.Api.exe`).
4. **Playwright via API key:** `ctx.route(BASE + "/**", ...)` adding the `authorization` header (own origin only). Selectors: worklog entries are `.worklog-tray-chip` (duration-only), editor is `.worklog-editor`, badges `.worklog-four-eyes-badge.upheld|.not-upheld`, roll-up `.task-four-eyes-rollup`; board Access dialog = click the top-left board name, then `[title="Board actions"]` (nth = board order, `click(force=True)`), menu item "Access".

## Findings worth keeping
- The roll-up renders nothing while a task has 0 approved entries (by design) - open a task that has approved time or it looks missing.
- `GET /api/worklog/entries?approvalState=approved` ignores the filter (returns all states); filter client-side.
- An entry attributed to a task answers a board-only edit with 400 ("work item derives the board"), so the clear-the-board bypass test needs a board-only entry or `{workItemId:0, boardId:0}`; both are 403 `four_eyes_required` for a preparer.
- UX gap (not a failure): for an agent key the Access-dialog switch renders enabled (`canSetFourEyes = isAdmin`, true at transport level) but the click is refused by the server and the checkbox snaps back.
- Two humans who both prepared one entry (B books for owner A) leave it unapprovable until a third human admin exists - consistent with "no admin override", just surprising with only two admins.

## Process traps
- `dotnet test --no-incremental` is an MSBuild "Unknown switch" error on SDK 10.0.300 (MSB1001). Use `dotnet build --no-incremental` then `dotnet test --no-build --filter ...`.
- Do not combine a trailing `&` with the Bash tool's `run_in_background`: the outer shell exits at once, the "completed" notification is premature and the log still holds the previous run; a foreground rebuild started meanwhile collides (CS2012 file lock on `obj/.../TaskManager.Api.dll`). Pick one mechanism.

## Cross-connections
- [[taskmanager-worklog-four-eyes-4687-implemented-preparers-snapshot-verdict-from-actual-approver-legacy-boot-proof]] (the build and its design)
- [[taskmanager-dev-bypass-admin-mismatch-seed-agent-key-3732]] (same dev-bypass-is-not-admin fact, there for an agent key)
- [[taskmanager-two-user-testing-via-agent-api-keys]] (agent keys as disposable second users; here the rule needs humans, hence the SQL seed)
