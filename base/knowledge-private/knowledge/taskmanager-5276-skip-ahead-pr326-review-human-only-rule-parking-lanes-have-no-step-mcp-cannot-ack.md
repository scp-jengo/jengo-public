# TaskManager 5276 - skip-ahead rule (PR #326) review: what it covers and where it stops

Reviewed and merged 2026-10-13 (merge 8097c3c on develop), task moved to testing, review_confidence 78 / test_confidence 72.
Follows the earlier review of PR #308/#311 (see taskmanager-5276-locked-stage-ui-per-zone-reason-buries-score-fields-spec-sequence-not-in-server-gates.md).

## What the rule does
- A HUMAN forward move on a governed (v2-generation) board that jumps over stages is previewed as `gated` with a `skip_ahead` failure (`WorkflowActionService.ApplySkipAhead`) and refused with 422 `skip_ahead` by `WorkItemsController.InvokeAction` until the body carries `skipAhead: true`. The dialog saves the entered scores first (`PUT /api/v2/task/{id}`), then runs the action acknowledged; the server adds a `[Moved ahead] Skipped X on purpose.` comment.
- `VerifyGateService.MissingScores` folds the three score gates so the dialog can ask for ALL missing scores at once (CheckScores alone stops at the first gate).
- Boundaries in `IsStageAdvance`: both ends need a canonical step (`BackwardTransitionMap.StepOf`), forward only, target at most Execute's to-do lane. Execute's review/testing lanes and Accept keep their hard gates (so the assumed-90 never has to cover implementation/review confidence).
- Agents are excluded entirely (their refinement flow goes Prioritize -> Refine); on a quotation board the policy graph already forbids refined -> planned/todo, those stay `blocked`.

## Gaps found (non-blocking, named in the task comment)
1. Parking lanes ('prioritization input', 'blocked', 'feedback') have `StepOf == null`, so a task parked there is never classified as skipping: Refine/Execute show `gated` with only the parking-exit comment gate. A human can leave 'prioritization input' straight to Execute with a comment.
2. MCP `invoke_action` never sends `skipAhead` and deliberately never sends `override`; a connector keyed to a HUMAN user is refused on any skip with a gate hint ("set the missing fields, then retry") that cannot succeed. Agent-keyed connectors are unaffected.
3. The assumed-confidence note in the move comment is built with `t()`, so it follows the UI language (NL user -> Dutch line next to the English `[Moved ahead]` line).
4. Order inside `InvokeAction`: the skip check runs before the data gates, so an unacknowledged skip on a `blocked` action (e.g. Plan with DoR unmet) answers 422 skip_ahead instead of the DoR reason. Harmless (the UI never offers a blocked zone) but visible to a raw API caller.

## How it was verified (reusable recipe)
- Reused worktree `C:\projects\taskmanager-5276`; merged develop (only `AGENT_PROGRESS.md` conflicted: keep both sides, pure addition), then `dotnet build --no-incremental`, full API suite (1859 pass + the 3 known WorkflowPolicyEngineApiTests failures, task 5335), full vitest (536 pass + the 34 known baseline failures; one ChecklistGateSettings flake passed alone and on the rerun).
- Real browser: `npx vite build` writes into `TaskManager.Api/wwwroot` (git-ignored), then a scratch API with its own DB: `ASPNETCORE_ENVIRONMENT=Development`, `ConnectionStrings__Default=Data Source=C:\temp\<x>\scratch.db`, and `JengoAgi__BaseUrl=http://<ip-address>:1` so nothing reaches the real coordinator on :8199; `dotnet run --no-launch-profile --no-build --urls http://<ip-address>:<port>`. Dev-bypass auth means `GET /api/auth/login` in a requests.Session logs in. `python scripts/verify-5276-skip-ahead.py http://<ip-address>:<port>` = 12/12. Kill the listening PID (`Get-NetTCPConnection -LocalPort`) and its `dotnet run` parent by PID only; delete the scratch DB.
- Stage-walk probe via `GET /api/items/{id}/actions`: from `next` the Refine action is `available` with no skip, Quote/Plan/Execute carry `skip_ahead`; 'someday'/'soon' still hit the scheduling-graph policy (`blocked`), unchanged by this PR.

## Traps hit this session
- `gh auth status` showed BOTH keyring accounts (<ci-account>, <ambient-account>) invalid. The working token is vault (`vault-api.py credential <project> <id>`, parse the JSON, never print it) exported as `GH_TOKEN` inside each Bash call; `gh api user` then says <ci-account> and the worktree's own `git push` worked as is.
- A `PUT {review_confidence, test_confidence, status:"testing"}` with no prior comment from the agent answered 422 gate `comment`, but the two scores HAD been saved (a refused status PUT does not roll the score fields back). Post the verdict comment first, then the status PUT. See taskmanager-mcp-workflow-actions-4769-202-pending-reply-omits-commentposted-and-comment-gate-needs-comment-before-status-put.md.
- The Bash tool here cannot hand `/c/...` paths to native Python; use `C:/...`.
