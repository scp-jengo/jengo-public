# Board 3 (Jengo Work): "move to review" does not exist; an implementing agent moves execute backlog -> execute ready

Task 5972 (move a Project into a folder of another Project, PR #549), 2026-10-20.

## What happened
The TODO prompt says "move the task to `review`". On JengoWork board 3 the lanes are the phase lanes, and:
- `PUT status=review` -> 400 `status 'review' does not exist on this list`
- `PUT status="review backlog"` from `execute backlog` -> 403 `transition ... is not in the allowed transitions configured for this lane`
- `GET /api/boards/3/swimlanes` shows `allowedTransitions` per lane (the workflow endpoint does not). For `execute backlog` (id 37) an AGENT may only go to `blocked` (36), `execute input` (39), `execute approval` (1767), `execute ready` (1768); `accept obsolete` is always reachable. Humans bypass the list.
- `PUT {"implementation_confidence":78,"status":"execute ready"}` -> 200, and the task landed in `review backlog` by itself (auto-advance), score echoed 78. That is the finished-implementation move on this board.
- `GET /api/items/{id}/actions` lists only phase actions (prioritize/refine/quote/execute/obsolete/ask_input/draft) and shows most as blocked; it does NOT show the `execute ready` target, so do not conclude "no move exists" from it.

## Second finding: dead session left an orphan worktree + dev server
The task already had a draft PR, a "Started" comment, and a worktree with a committed first pass plus a large uncommitted second pass, 10 minutes quiet. Adopted after three identical `git status`/`git diff` hashes over ~3 min and no compiler process. `dotnet build` then failed (MSB3027) because the dead session's own dev server (PID found by the build's own "locked by .NET Host (18728)" message, listening on 58972) held `bin/Debug/.../TaskManager.Api.dll`. Stopping that one PID fixed it. The uncommitted diff was good work (folder visibility for a nested Project, picker asks the target Project) - verified, committed, pushed, PR body rewritten.

## Verification recipe that worked
Baseline compare for a red full suite: detached worktree of `origin/develop`, run the suite on both trees, diff the red test NAMES (`comm`). 47 red on both, none new. Throwaway server: `ASPNETCORE_ENVIRONMENT=Development`, `ASPNETCORE_URLS`, `ConnectionStrings__Default=Data Source=<scratch>.db` via `Start-Process -PassThru` (keep the PID, stop only it). Unscoped MCP key for the scratch DB: insert into `ApiKeys` (`TokenHash` = uppercase SHA-256 hex of the token, `UserId`=1); `mcp-server/smoke-stdio.mjs` then drives tools over stdio.

## Reuse
- Before any final status PUT on board 3, read `allowedTransitions` of the current lane from `/api/boards/{id}/swimlanes`.
- See also [[taskmanager-5621-stale-fire-retry-regressed-accepted-task-park-in-execute-input]] and [[jengowork-status-put-needs-comment-first-gate-comment-5896]].
