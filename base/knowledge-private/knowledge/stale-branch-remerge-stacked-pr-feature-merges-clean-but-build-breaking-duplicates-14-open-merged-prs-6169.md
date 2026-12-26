# "Merged stale branch" PR whose feature shipped via a STACKED PR merges cleanly but does not build (task 6169, 2026-10-20)

## Trigger
JengoWork task 6169 "Merged stale branch: feat/4150-agent-management-api" (board 1, jengo-agi) arrived as a BACKLOG refinement. The description and PR body say "Complete Agent Lifecycle Management API v1 ... 8 endpoints, Lango gate, 2 MCP tools". PR `<github-org>/jengo-agi#305` (head `feat/4150-agent-management-api-merged`, e2c8307, base develop) is OPEN/MERGEABLE, +119/-6 over 7 files. It looks like a real feature PR. It is not.

## What was actually true (all verified live)
- **The PR does not build.** `dotnet build tools/JengoAGI.Tests/JengoAGI.Tests.csproj -c Debug --no-incremental` on the PR head: 2 x CS0152 (`case "get_agent_health"` and `case "get_agent_job_status"` appear twice in `McpConnector.CallTool`, lines 733/752 from the PR and 782/801 already on develop). With McpConnector restored to develop's version, the two test files fail with 12 x CS1503: the PR rewrote every `HandleRpc(..., subject, ct)` call to `(..., subject, _reconciler, ct)`, but develop's signature is `(..., subject, ct, services = null)`.
- **Develop already has the whole feature.** `Services/ManagementApi/{LangoApprovalGate,ManagementApiContracts,ManagementApiEndpoints,ManagementConsoleEndpoints}.cs`, `ManagementApiTests.cs`, `ManagementConsoleTests.cs`, and the two MCP tools all came in with fc15a37 (PR #287, "Build Agent Control Center UI ... [4151]", merged 2026-10-17). #287 was *stacked on* #235 (the original task-4150 PR), so it carried 4150 inside it. The original #235 and #288 are CLOSED.
- Develop `e685d00` builds with 0 errors and 85/85 tests pass for `ManagementApiTests|ManagementConsoleTests|McpTaskRunsWriteGateAuditTests|OperationalStateServiceTests`.
- The PR's `AGENT_PROGRESS.md` +30 lines duplicate the `## 2026-09-30 - task 4150` section already at line 2659 on develop; `Program.cs` +1 is a second copy of `using JengoAGI.Services.ManagementApi;`; `ManagementApiEndpoints.cs` +1 is a blank line.
- The only valuable residue is the 5-line `.secretscan-ignore` addition (3 test files). Hook proof: stage `ManagementConsoleTests.cs`, `TestPipelineServiceTests.cs`, `TestSuiteRunnerTests.cs` in a scratch repo, run `jengo-system-private/tools/hooks/pre-commit-secret-scan.py`: exit 1, 5 hits, all fake fixtures (`[key removed]...` canaries, `deploy-user:user@example.com`). The scanner only looks at STAGED files, so on develop it stays dormant until someone edits those files.

## Why this member of the family is different
Earlier members (6161-6170, 6178) were empty re-merges or allowlist-only residue. This one carries real, *textually conflict-free* hunks that are semantic duplicates: the stale branch's commits and develop's stacked-PR copy of the same feature differ just enough that git keeps both. Every "kept both" line in the merge notes ("develop added X ... kept it") is a clue. Rule: for a stale-branch PR, never infer "ready for review" from a clean merge; build the head.

## Scale of the allowlist overlap
`gh pr list --state open` filtered on head ref ending `-merged` showed 20+ open pipeline PRs on 2026-10-20; at least 14 of them add lines to `.secretscan-ignore` (#304-#307, #309, #310, #313, #315-#321, plus #298/#299 earlier), 6+ are empty. They all conflict with each other on one hunk. Right action: land the allowlist ONCE (the complete-set PR, #299 per the 6170 note) and close the rest unmerged. #305 and #310 (+621/-16, control-center UI re-merge) carry far more than the allowlist and need the same build check before anyone merges them.

## Race
Phase 1 showed the owner's comment "Moving directly to review ..." (the pipeline announcing its own move). After ~25 tool calls the task was at `review` (orderindex 11 >= refined 3), pre-scored 21/8/8/90, so the live-status guard stopped every write. No ClickUp action, silent exit. Treat that comment as the trigger to re-GET status after each investigation step, and keep findings durable (this doc), because the guard will not let a late finding reach the task.

## Harness traps hit
- `dotnet test --no-incremental` -> MSB1001 "Unknown switch". Use `dotnet build --no-incremental` then `dotnet test --no-build --filter ...`.
- `MSYS_NO_PATHCONV` unset: `git show origin/develop:.secretscan-ignore` is mangled by MSYS (colon path). Set it for that one command only.
- `gh pr checks` / `statusCheckRollup` fail with "Resource not accessible by personal access token" for the vault PAT; use REST (`gh api repos/<r>/pulls/<n>`).
- Default `GH_TOKEN` (<ambient-account>) cannot see <ci-account> repos; vault works. Hold it in a shell variable only (I briefly wrote it to a temp file and deleted it; unnecessary).

## Reuse
Order of checks for any "Merged stale branch" task: (1) `compare/develop...<head>` file list and hunks, (2) `git log -S` / `ls-tree` on develop for the named feature paths, (3) build the head in a detached scratch worktree, (4) hook-run any allowlist, (5) re-GET task status before every write. Related: `stale-branch-merged-pr-net-diff-secretscan-allowlist-only-feature-shipped-earlier-backlog-dispatch-races-review-6162.md`, `stale-branch-sibling-merged-prs-add-overlapping-secretscan-allowlist-lines-6170.md`, `jengomail-merged-stale-branch-pr-with-real-diff-left-conflict-marker-build-broken-6156.md`.
