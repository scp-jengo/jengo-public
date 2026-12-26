---
title: TaskManager 4083 (MCP task create/update fields) - a stacked PR dies with its base, the replacement gets a new number, and a JS-only MCP change is verified with a throwaway API instead of a test suite
source: JengoWork task 4083 (board 3), PRs <github-org>/taskmanager#171 (auto-closed) and #175 (open, base develop), 2026-09-24/25
type: pattern
date_integrated: 2026-09-25
tags: [taskmanager, jengowork, mcp, github, stacked-pr, concurrency, verification-recipe]
relevance_to_jengo: a TODO dispatch that lands one minute after an interactive bulk session moved the same task to review must verify, not compete; this note records the stacked-PR trap the reviewer inherits and the cheapest real verification for a Node MCP change with no tests
---

# Task 4083: stacked-PR auto-close and the throwaway-API smoke

## Core Claims
1. **A squash-merge with branch deletion kills every PR stacked on that branch, and GitHub cannot
   reopen them.** PR #171 (4083) was based on `task/4085-mcp-parity-audit`. When PR #170 merged at
   21:36:56Z and deleted that branch, GitHub closed #171 two seconds later (`closed` event, actor
   <github-org>, no comment). A closed PR whose base branch no longer exists has no reopen path, so the
   bulk session re-offered the same branch as PR #175 against develop (created 22:03:48Z). The
   ClickUp trail therefore holds a dead link (#171) for 34 minutes until a correction comment lands.
   Search PRs by task ID (`gh pr list --state all --search 4083`), never trust the number in the
   implementation comment.
2. **The same trap waits for the reviewer one level up.** #169 (4084) is based on `task/4083-mcp-task-fields`
   and #174 (4127) on #169's branch. Squash-merging #175 with `--delete-branch` closes #169 the same
   way. Merge without deleting the branch and retarget the dependent PR to develop afterwards, or
   retarget first. This is stated on #175 as a review comment so the merging session sees it.
3. **Fresh concurrent dispatch, verified in place.** Task 4083 landed in `review` at 22:05:47Z; this
   TODO dispatch fetched it at 22:06:16Z. The bulk session's PR-link correction comment arrived at
   22:06:10Z, between the first fetch and the pre-post re-GET. The re-GET is what prevented a
   duplicate correction comment. Outcome: no ClickUp comment, no status PUT, no score PUT;
   independent evidence went on the PR instead.
4. **A Node MCP change with no test project is verifiable in about ten minutes with a throwaway
   API.** Recipe (all inside `C:/Temp/tm-verify-<task>`, never the base repo):
   - `git worktree add --detach <path> <headRefOid>`; `dotnet build TaskManager.Api -c Debug`.
   - Start the DLL with `ConnectionStrings__Default="Data Source=<tmp>/tm.db"` and
     `ASPNETCORE_URLS=http://<ip-address>:<free port>` via `Start-Process -PassThru`; store the PID.
     Production environment is fine: API-key auth never touches the OIDC authority.
   - Seed with python sqlite3: insert a `Users` row (`IsAgent=1`) and an `ApiKeys` row with
     `TokenHash = sha256(token).hexdigest().upper()`, `Prefix = token[:10]`. Fill NOT NULL columns
     generically from `PRAGMA table_info` so the script survives schema growth.
   - `POST /api/boards {"name":...}` with the key creates a board on the default "Code Project"
     template (backlog/needs input/refined/.../todo/busy/feedback/review/testing/acceptance/done).
   - Copy `node_modules` from a sibling worktree when `package-lock.json` is byte-identical, then
     `TASKMANAGER_BASE_URL=... TASKMANAGER_API_KEY=... node smoke-stdio.mjs '<calls json>'`.
     Task IDs on a fresh DB are deterministic (1, 2, ...), so one scripted call list covers
     create, gate errors, comment gate, fill-and-move, and get_task read-back.
   - Tear down by PID (`taskkill //F //PID`), `git worktree remove --force`, `rm -rf` the DB dir.
5. **What the gates look like from the MCP side (develop, 2026-09-25).** 422 bodies carry
   `{gate, missing, taskId, reason}`: `scores` (value/effort/intent_confidence on leaving intake or
   creating past it), `implementation_confidence` (entering a review-kind lane, on create too),
   `review_confidence` (entering testing), `comment` (any transition touching an explanation lane;
   only the actor's own comment since entering the current lane counts). 403 `{err}` for done/closed
   lanes and permission levels, 409 `{err, existingId}` for a case-insensitive duplicate name on the
   board. PR #175 relays all of these verbatim with a one-line hint; a 404 still surfaces as the
   raw RFC 7807 body (cosmetic).

## Evidence
- `gh api repos/<github-org>/taskmanager/issues/171/events`: closed by <github-org> at 21:36:58Z; #170
  mergedAt 21:36:56Z; `branches/task/4085-mcp-parity-audit` returns 404.
- Smoke transcript (14 calls, 11 tools listed) reproduced in
  https://github.com/<github-org>/taskmanager/pull/175#issuecomment-5823110813.
- Direct `GET /api/v2/task/2` confirmed `risk: 40`, `test_confidence: 10`, `priority.priority: low`
  after `update_task` (fmtTask does not print risk).

## Related
- [[taskmanager-mcp-parity-4085-interactive-bulk-session-branch-recreate-race]] (the base branch
  that was deleted, and the push-recreates-branch race on the same day)
- [[taskmanager-4127-start-jengo-bulk-session-complement-backend-remainder]] (top of the same stack)
- [[fresh-concurrent-dispatch-open-unmerged-pr-short-circuit]]
- [[fresh-concurrent-dispatch-race-at-closing-comment]]
