---
title: jengo-agi offline/fallback ladder (task 1046) - the hard rule lives in the guard, the ladder only decides WHEN
source: task 1046 (PR <github-org>/jengo-agi#242, stacked on #241 / task 1045), 2026-09-30
type: architecture + gotchas
date_integrated: 2026-09-30
tags: [jengo-agi, dispatch, developer-identities, execution-guard, policy, events, testing]
relevance_to_jengo: hub-v1 says inference runs on the developer's own node; this is what happens when that node is gone, without ever borrowing someone else's subscription
---

# Offline / fallback ladder

## Shape
`DeveloperDispatchService` (task 1045) queues `execute-task` on the owner's linked node. Task 1046 adds, in
`DeveloperDispatchService.Policy.cs`, a tick-driven ladder for every dispatch still `Queued`:
queue with TTL -> reassign to an EXPLICITLY configured delegate (ownership transfer, `previousOwners`) -> release to Jengo's
own API-billed identity (state `ApiFallback`) -> `stalled` (one comment, wait for a human). `DispatchPolicyEngine.Evaluate`
is a pure function of (record, policy, clock, facts); `DispatchPolicyConfig` reads `DispatchPolicy:*` on every call
(per-project overrides replace, never merge).

## The rule is enforced by types, not by the ladder
* `ExecutionGuard.AuthorizeNode` (owner's own linked node) and `AuthorizeServerApi` (active, claude-allowed,
  `BillingMode == "api"`, owned by no developer) are the ONLY sources of an `ExecutionAuthorization`
  (abstract, `private protected` ctor, one private subtype). `NodeRegistryService.QueueExecuteTask` demands one for
  that node; a server-identity grant cannot queue on a node (test).
* `CheckServerRun` re-asks the guard on EVERY server run of a released task and returns the ONE identity to use;
  `AgentCoordinator.ExecuteClaudeCodeSessionAsync` applies it (`ApplyActiveClaudeAccountEnv(..., identityIdOverride)`),
  still through the 4285 provider gate. A revoked / re-billed / developer-owned identity stops the run mid-flight.
* `BillingMode` is declared by the human who provisions the identity (`POST /api/agent-identities billingMode`);
  Jengo never inspects a credential to decide. Default `subscription`, so every pre-existing identity - the shared
  `default` login included - can never qualify as the fallback.
* The API fallback is OFF by default (`ApiFallback.Enabled=false`): who pays is the owner's call. A human can still release
  ONE dispatch from the Dispatch tab; that click is the per-task authorization.

## Audit
Every rung = `dispatch.policy_decision` event (`refs.identity` = the developer the decision is about; payload
`decision/trigger/reason` + per-decision fields) + a task comment + a timeline entry. Documented in
`events/SCHEMA.md` (`dispatch` stream) - the schema file had no dispatch section until this task.

## Gotchas met while building it
1. **The service hands out its LIVE record objects.** A test that keeps `res.Record` sees `CommandId`/`OwnerSlug`
   mutate after a reassignment and asserts against the NEW command id (three false failures, and one that made a late
   result from the old node look like a normal result). Snapshot what you compare (`OriginalCommandId`) before acting.
2. **Chunked request bodies have no `Content-Length`.** `HttpClient.PostAsJsonAsync` (and browsers' `fetch` with a
   stream) may send chunked; `ctx.Request.ContentLength is > 0` then reads as "empty body" and silently drops
   `{developer, reason}` (400 "developer is required"). Read the stream instead.
3. **A withdraw is the arbiter of a race, not a state check.** Reassign/API-fallback only proceed if
   `TryWithdrawCommand` succeeds; otherwise the node fetched it in the last instant and the record is still `Queued`
   for one more tick. Late results from a withdrawn command are kept as a comment (`SupersededCommandIds`) and never
   move the task.
4. **Port 5199 (the demo-harness default) can be held by another concurrent session's process** - use a different
   `--port`, and stop your own harness by the PID found through its command line/port, never by image name.
5. Stacked PR (#242 on #241): after #241 is squash-merged GitHub retargets #242 to develop but its branch still
   carries #241's original commits - merge `develop` into the 1046 branch and resolve, do not rebase.

## Not done (by design)
Auto-assignment (1044), the Desktop `execute-task` handler (board 11 task 1040), provisioning the real API-billed
identity and its billing (the owner), moving a `Delivered` (already running) command.

## Connections
`jengo-agi-agent-identity-isolation-4285-scope-boundary-plus-canary-leak-test-pattern.md` (the provider gate the override
still goes through), `jengo-agi-provider-credential-isolation-4285-refined-one-admin-account-global-pool-no-identity-concept.md`,
`python-text-mode-patch-script-converts-lf-repo-to-crlf-whole-file-diff.md`.

## Update 2026-10-04: merged
PR #242 was merged into develop (merge commit ec17ef0) after the owner's "yes please do what is needed" answered the review's merge-and-deploy question. develop had not moved since #241, and the merge commit's tree was identical to the reviewed head's tree, so the review's 1037/1037 evidence applied unchanged. The API fallback ships off with no delegates. Task went todo -> busy -> review -> testing (see [[jengowork-held-merge-approval-then-human-ok-todo-session-merges-lane-path-comment-gate-per-hop-1046]]). Still untested: a real jengo-desktop node (task 1040) and a real api-billed identity.
