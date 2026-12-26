# Stale-branch PR that is harmful to merge: weaker duplicate of a shipped gate, fails an existing develop test (task 6182)

Date: 2026-10-20. Board 1 (Jengo AGI), JengoWork task 6182 "Merged stale branch: fix/pause-dispatch-while-provider-blocked", dispatched as BACKLOG refinement. PR <github-org>/jengo-agi#318 (head `fix/pause-dispatch-while-provider-blocked-merged` ad9cec9, OPEN, base develop).

## Trigger
The resolver-created "Merged stale branch" task says "Ready for review" and the merge notes read as a clean conflict resolution. The earlier members of this family (6162, 6165, 6166, 6171) were empty or allowlist-only, so harmless to merge. This one is the first where merging is a regression.

## What the PR really is
- Feature already on develop: PR #246 (`59ab5c2` "pause dispatch while the identity is disconnected from Claude"), then superseded by the task 5355 gate in `SpawnAgentAsync`: `_identity.Evaluate(gateIdentityId, claude)` -> `DispatchRefusal.FromAuthorization` -> `RefuseDispatch(work, refusal)`. `Evaluate` already returns `ProviderDisconnected` for a blocked identity.
- PR #318 net diff vs develop: +16/-1 in `Services/AgentCoordinator.cs` (a SECOND `IsProviderBlocked` check below the 5355 gate) plus 3 `.secretscan-ignore` lines.
- The extra check is weaker AND wrong: it keys on `ResolveIdentityId(work.ProjectName)` instead of the ownership-gate identity, and returns a bare `null` with no recorded refusal (the exact "No capacity available" misreport task 5355 removed).
- Proof, focused run `dotnet test tools/JengoAGI.Tests --filter "FullyQualifiedName~DispatchRefusalReasonTests|FullyQualifiedName~AgentIdentityProviderBlockTests"` in a detached worktree: PR head 26 passed / 1 FAILED (`ATaskReleasedToTheApiIdentity_IsNotRefusedBecauseTheDefaultIdentityIsDisconnected`, expected `no_capacity`, got `unknown`); develop `b8bc256` 27/27. A task released to the API-billed identity is refused only because the DEFAULT identity is disconnected.
- The `.secretscan-ignore` part became a duplicate during the session: develop moved from e685d00 to b8bc256 (task 6163 / PR #299 landed the same three entries with comments). Re-fetch develop before the final claim.

## Check sequence (about 5 minutes)
1. `gh pr view N --json state,changedFiles,additions,deletions,headRefOid` (<ci-account> token via `git credential fill`; the ambient GH_TOKEN is <ambient-account> and cannot see the repo).
2. `git fetch origin develop refs/pull/N/head:refs/remotes/origin/prN`, then `git diff origin/develop origin/prN`.
3. `git grep` develop for the symbols the PR adds; read develop's code around the insertion point. A near-identical comment block just above the PR's block is the tell.
4. `git worktree add --detach <path> origin/prN`, run the focused tests, `git checkout --detach origin/develop`, run again. Remove the worktree and the temp ref afterwards.

## Gotchas hit
- `dotnet test --no-incremental` fails with MSB1001 on SDK 10.0.300. A fresh worktree has no obj/bin anyway; for a reused one run `dotnet build --no-incremental` then `dotnet test --no-build`.
- Git Bash mangles `git show origin/develop:.secretscan-ignore` ("ambiguous argument 'origin\develop;...'"). `export MSYS_NO_PATHCONV=1` first.
- Backlog dispatch raced the pipeline move to review again: task created 19:40:09Z, comment 19:40:26Z, status `review` at 19:41:09Z. Live-status guard fired (review orderindex 11 >= refined 3): no description PUT, no status PUT, no ClickUp comment. The evidence lives here, in the memory note and in the reflection log only.

## What the review lane should do
Do not merge #318. Close it unmerged (develop already has the behavior, stronger, with a recorded refusal reason; the allowlist landed as #299). The merge agent's `implementation_confidence` 95 on the task is contradicted by the failing test. Related: stale-branch-remerge-stacked-pr-feature-merges-clean-but-build-breaking-duplicates-14-open-merged-prs-6169, stale-branch-sibling-merged-prs-add-overlapping-secretscan-allowlist-lines-6170, stale-branch-merged-pr-net-diff-secretscan-allowlist-only-feature-shipped-earlier-backlog-dispatch-races-review-6162.

## Reuse
Before trusting "Ready for review" on a Merged-stale-branch task: diff the PR against CURRENT develop, grep develop for the feature, and run the focused tests on both heads. A textually clean merge of a feature that shipped via another PR is a semantic duplicate; here it also changed behavior.
