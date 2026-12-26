---
title: jengo-agi dispatch review (task 1045, PR #241) - retry loops that only retry the last step lose the PR link, results must be node-scoped, DI ValidateOnBuild for an un-bootable Program.cs, and a jengo-agi merge IS a deploy
source: task 1045 review session (PR <github-org>/jengo-agi#241, merge commit 2243914), 2026-09-30
type: review-pattern + recipe + ops-fact
date_integrated: 2026-09-30
tags: [jengo-agi, dispatch, review, outbox, idor, di, self-deploy, stacked-pr]
relevance_to_jengo: the next review of a jengo-agi PR that ingests results from a remote node, retries board writes, or touches Program.cs wiring can apply these four checks directly
---

# What the review found (both reproduced on the PR head before fixing)

## 1. A retry tick that retries only the final step loses the earlier side effect
`DeveloperDispatchService.IngestResultAsync` did: (a) set state Completed + `PendingHandoffStatus = review`,
(b) `PostCommentAsync("PR created: <url>")` and IGNORED its bool, (c) `TryHandoffAsync` (move to review).
`JengoWorkMonitor.PostTaskCommentAsync` fails OPEN (returns false on any non-2xx / exception). With the board down
when the result arrived, (b) was silently dropped, (c) failed and was retried by the tick - and when the board came back
the tick moved the task to `review` with NO PR link on it. `OrchestrationService.TryReconcileMergedReviewAsync` keys on
the last github PR URL found in the task's comments, so the merge detection had nothing to find. The node never
re-sends a result and the record was already Completed, so nothing could repair it.

Fix pattern (the review's commit 0d9aa25): persist the comment on the record (`PendingHandoffComment`), post it FIRST,
clear it only on success, and only then move; the tick retries both; cancel carries an unposted PR link in its own
comment. Test the ordering with a fake board whose comment call can be switched off (`CommentsOk`), not just the move.

General rule: whenever a hand-off is "side effect A, then state transition B" and only B is retried, A needs its own
persisted pending marker. A fail-open helper returning bool that the caller discards is the tell.
Related: [[fail-open-empty-list-used-as-ground-truth-in-diff-gate-750]] (same family: fail-open helper trusted by a caller).

## 2. Correlating a node's result by command id alone
Results were matched with `_records.FirstOrDefault(r => r.CommandId == res.CommandId)` and never compared to the node
that sent the heartbeat. A command id is not a secret (the dashboard's `GET /api/developer-dispatch` lists it), so
another developer's enrolled node could complete someone else's dispatch and inject an arbitrary PR URL
(`https://github.com/evil/repo/pull/1`) into the task comment and the review hand-off. Fix: require
`record.NodeId == node.Id` before ingesting. This is the inbound half of the hard rule the PR enforced outbound
(ExecutionGuard: owner-linked node only) - check BOTH directions when a PR adds a guard.

## 3. DI wiring test when Program.cs cannot be booted
jengo-agi's Program.cs starts the live orchestrator, so the PR author could not boot it. A cheap substitute that
actually catches startup-time DI breaks: a test that registers the REAL types exactly as Program.cs does and builds
`BuildServiceProvider(new ServiceProviderOptions { ValidateOnBuild = true, ValidateScopes = true })`, then resolves the
new service and asserts the new hosted service is present (`DeveloperDispatchWiringTests`). Non-obvious bits:
`AddSignalR()` needs an `IHostApplicationLifetime` (a real host supplies it) - register a 4-line stub or
`ValidateOnBuild` fails on SignalR's own internals, not on your services; and MS DI only considers PUBLIC constructors,
so the `internal` test-seam constructors added to `NodeRegistryService` / `ExecutionGuard` do not confuse it.

## 4. Merging a jengo-agi PR deploys it (confirmed with evidence, not memory)
`SelfDeployService` is `Enabled: true` in `C:\deployed\jengo-agi\appsettings.json`, checks origin/develop every 30 min,
throttles to one deploy per 6 h and drains agents first (MaxDrainHours 2). `C:\deployed\jengo-agi\logs\self-deploy.log`
lines "starting deploy for <sha>" match develop merge commits one to one (e.g. 07e4bf3 = "Merge pull request #212",
deployed 2026-09-27 20:58Z). Reviewers have been merging jengo-agi PRs anyway (#212, #237, #239, #241), so the working
convention is: merge on approval, say plainly in the task comment that the merge ships at the next SelfDeploy window,
and rely on verification (tests, DI wiring test, harness selfcheck) instead of a boot. Older notes that say "merged,
deploy pending" for #210/#211 describe a deploy that in practice ran on the next window.
A revert would also wait up to 6 h for the throttle - another reason to make the wiring test part of the PR.

# Stacked PR handling used here
PR #242 (task 1046) was based on `feat/1045-execute-task-dispatch`. `gh pr merge --squash --delete-branch` would have
auto-closed #242 (its base branch vanishes) and a squash leaves the successor's history diverged from develop. Used a
regular merge commit and kept the branch instead (this repo already has merge commits); the 1046 side then retargets to
develop and merges develop in.

# Verification technique
Write the suspected defect as a throwaway probe test FIRST and run it against the untouched PR head (both failed as
predicted), then fix, then turn the probes into permanent regression tests. Cheaper and more convincing than a
CHANGES REQUESTED round trip, and it left the branch strictly better than found.

# Connections
- Server design and ladder: [[jengo-agi-offline-fallback-ladder-1046-guard-enforced-api-identity-and-test-traps]]
- Channel this rides on: [[jengo-agi-node-registry-heartbeat-command-channel-already-wired-1045]]
- Comment-before-status-move gate on JengoWork (post your OWN comment before the status PUT, else 422 gate=comment):
  [[jengowork-epic-todo-dispatch-drive-children-unblock-comment-before-move-gate-3629]]
