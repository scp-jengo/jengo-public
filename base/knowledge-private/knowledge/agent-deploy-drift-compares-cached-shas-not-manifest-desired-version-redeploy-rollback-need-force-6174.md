---
title: Agent deploy reconciler - drift compares CACHED observed SHAs, so Redeploy and Rollback from the dashboard start nothing unless the reconcile call is forced
source: task 6174 (jengo-agi, PR #310 Control Center tab, fix round after a CHANGES REQUESTED review)
type: discovery
date_integrated: 2026-10-20
tags: [jengo-agi, agent-deploy, reconciler, drift, rollback, redeploy, control-center, stale-branch, dashboard]
relevance_to_jengo: any UI or tool that "redeploys" or "rolls back" through POST /api/agent-deploy/manifests/{id}/reconcile silently does nothing in the normal, healthy case; the same trap applies to the Management API and MCP callers
---

# Drift is observed-vs-observed, not manifest-vs-observed

## Core Claims

1. **`AgentDeployReconciler.DetectDrift` never looks at `manifest.DesiredVersion`.** It compares the cached
   `AgentActualState.RunningCommitSha` with the cached `AgentActualState.DesiredCommitSha` (the HEAD of the desired
   version "at the time of the last reconcile check"), plus service status and the last health-check outcome.
   After a successful deploy the job writes `Running == Desired == deployedSha`, so drift says `InSync` until a node
   reports a new `DesiredCommitSha`.
2. **So "Redeploy" and "Rollback" were no-ops for a healthy manifest.** `POST .../reconcile` returned
   `{"inSync":true,"message":"Already in sync"}` without starting a job. Rollback in the Control Center did
   `PUT manifest {desiredVersion: previousCommitSha}` and then reconcile; the PUT changes the manifest but not the
   cached actual state, so drift stayed in sync and no job started (the UI then toasted `job started: undefined`).
   The first review clicked through a mocked API and marked Rollback as working; a mock cannot show the server's
   drift rule. The gap was found by reading `DetectDrift` and the job code, not by the browser run.
3. **Fix shape (PR #310, commit 209eb97):** `POST .../reconcile?force=true` and the pure decision function
   `AgentDeployControlCenter.ResolveReconcile(manifest, drift, force)`: out of sync -> the recommended action
   (force or not); in sync + force + active -> `redeploy`; in sync + force + inactive/decommission -> 409. Without
   `force` the endpoint is unchanged. Unit-test the decision, host the endpoints with `UseTestServer`.
4. **Health display needs `AgentActualState`, not `AgentDriftReport`.** The drift report has no service status, health
   result or SHAs. The only `actual-state` route is the node-facing POST on `unprotectedPaths`; do not add a dashboard
   GET under that path (the auth middleware matches by prefix). The read endpoint is `GET /api/agent-deploy/health[/{id}]`,
   behind the dashboard login. A manifest nobody has reported on is `observed:false` -> show "not reported", never
   a fabricated status.

## How to apply

- When wiring any new "deploy again" or "roll back" caller, decide what it does if drift says in sync; the default
  endpoint answers "nothing to do" and that is the common case right after a good deploy.
- A mocked-API browser check proves the UI; it cannot prove the server's drift rules. Read `DetectDrift` before
  claiming a button works, and make the mock mirror the server's in-sync behaviour (the 6174 fix-round mock answers
  `inSync` to an unforced reconcile and starts a job only with `force`).
- Rollback still pins `manifest.desiredVersion` to the previous SHA (unchanged); someone has to set it back to a
  branch afterwards. Not fixed here.

## Related

- Stale-branch re-merge PRs (tasks 6161-6185) are mostly empty or allowlist-only; this one (6174) carried a real UI
  feature plus two build breaks from the merge (CS0136, a `reconciler` parameter next to develop's own local), so check
  the diff before assuming "empty re-merge" ([[jengowork-agent-review-move-needs-busy-hop-comment-and-manually-linked-pr-evidence-gate-3833]]
  for the busy-hop + comment + linked-PR sequence needed to move such a task to review; `evidence_unverifiable` was a
  transient GitHub lookup failure, one retry passed).
