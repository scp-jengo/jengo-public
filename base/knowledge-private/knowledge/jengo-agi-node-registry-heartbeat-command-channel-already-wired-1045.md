---
title: jengo-agi's node enroll/heartbeat/command channel already exists and is production-wired — the dev-identities backlog cluster is missing the developer layer, not the transport layer
source: JengoWork task 1045 refinement ([dev-identities] Dispatch assigned tasks to owner node + ingest PR results), 2026-08-30
type: discovery
date_integrated: 2026-08-30
tags: [jengo-agi, node-registry, heartbeat, dev-identities, refinement, pr-ingestion]
relevance_to_jengo: the entire "dev-identities" backlog cluster (JengoWork board 1 tasks 1039-1046) reads, from titles alone, as a from-scratch build — but the transport half is already real code, which changes both scope and risk for every task in the cluster
---

# NodeRegistryService already implements enroll -> heartbeat -> command -> result; dev-identities tasks build the developer/assignment layer on top of it

## Core Claims

1. `<jengo-root>-agi\Services\NodeRegistryService.cs` plus endpoints in `Program.cs`
   (~lines 1502-1618) already implement a full, production-wired node command channel:
   `POST /api/node-agent/enroll` (shared key, issues a token — only its SHA-256 hash is
   stored), `POST /api/node-agent/heartbeat` (node-token auth; server returns
   `pendingAccessRequests` + queued `commands`, clearing the queue once delivered),
   `GET /api/nodes` / `GET /api/nodes/{id}` (OIDC-protected dashboard read), and
   `POST /api/nodes/{id}/command` (queues a `NodeCommand{Type, Arg}`). This is not a design
   doc or a stub — it is live, deployed code with real auth on both the node side (token) and
   the dashboard side (OIDC).
2. The command-type allowlist is hardcoded and narrow: `Program.cs` ~line 1596,
   `new[] { "diagnose", "reconcile", "repair", "update", "scaffold" }`. There is no
   `execute-task` type yet — adding one is a small, explicit allowlist edit, not new
   infrastructure.
3. `NodeCommandResult` (`CommandId, Type, Success, Detail, CompletedAt`) already exists and is
   appended to a node's last-20 results on heartbeat — but today it is purely node-scoped
   telemetry. Nothing links a `NodeCommandResult` to a JengoWork/ClickUp task.
4. Separately, `OrchestrationService.TryReconcileMergedReviewAsync`
   (`Services/OrchestrationService.cs` ~1400-1449) already has a complete, working PR -> task
   pipeline: it regex-extracts a GitHub PR URL from a task's **comments**, calls
   `GitHubMonitor.CheckPullRequestMergedAsync` (`gh pr view`), and on merged-with-no-gaps sets
   the task to `testing` + posts a comment. This pipeline's only PR source today is comment
   text — it has no awareness of nodes or commands at all.
5. `JengoNode` (the entity `NodeRegistryService.cs` manages) has no developer-identity or
   ownership field (`Id, Name, Machine, OsVersion, AppVersion` only) — there is currently no
   way to resolve "task assigned to developer X" to "which enrolled node is X's machine."
   There is also no Jengo Desktop client repo checked out locally
   (`<jengo-root>-desktop` does not exist) — the client side is referenced only from
   server comments/config keys.

## Implications for Jengo

The "dev-identities" cluster (board 1, tasks 1039-1046, all `backlog` as of this refinement)
is not building a heartbeat/command transport from zero — that transport is done and load-
bearing in production already (it already serves `diagnose/reconcile/repair/update/scaffold`).
What's actually missing is the *developer* layer on top of it: identity/ownership linking a
person to a node (task 1043), responsibility-based task assignment (task 1044), a new
`execute-task` command type end-to-end (server allowlist + task 1040's Desktop-side handler,
itself gated on task 1039), and wiring a command result back to a JengoWork task (task 1045
itself). Refining or implementing any task in this cluster should start from
`NodeRegistryService.cs` and the two endpoints above, not from the (non-existent)
`jengo-knowledge-private/proposals/2026-08-jengo-agi-developer-identities/DESIGN.md` the
tickets themselves cite — that design doc path does not exist in the repo; the tickets'
own Problem/Solution text plus the live code are the actual source of truth.

The cleanest design for "ingest PR results" (task 1045's own ask) is to NOT build a second
PR-tracking mechanism parallel to `TryReconcileMergedReviewAsync` — instead, once a node's
`execute-task` result reports a PR link, post that link as a normal comment on the originating
JengoWork task. The existing comment-scanning merge-reconciliation pipeline then picks it up
for free, with zero new PR-polling code. This keeps the hub-v1 principle intact (server does
no inference, and now also does no *new* build/deploy-adjacent logic — it reuses what already
merges PRs today for agent-authored work).

## Connections to Existing Knowledge

- [[jengo-agi-external-agent-host-spawn-pattern-autonomousagentservice]] — a different
  "external agent" mechanism (`RegisterExternalAgentAsync` et al.) for spawning Claude
  sessions ON this host for dashboard visibility; NOT the same thing as the node/developer
  heartbeat channel documented here. Don't conflate the two — one is about jengo-agi spawning
  its own agents, the other is about remote developer machines checking in.
- [[jengoagi-health-tab-is-the-existing-observability-stack-not-heartbeat-checker]] — a prior,
  unrelated "heartbeat" naming collision in this same codebase (an active HTTP-poller Health
  tab vs. a passive scheduled-task dead-man's-switch). This doc adds a THIRD distinct
  "heartbeat" concept in the jengo-agi vocabulary: the node-agent enroll/heartbeat channel.
  Three different mechanisms now answer to "heartbeat" in this ecosystem — always check which
  one a ticket actually means before assuming code exists or doesn't.

## Actionable Takeaways

- Before refining or implementing ANY board-1 task 1039-1046, read `NodeRegistryService.cs`
  and `Program.cs` ~1502-1618 first — the transport is real, don't re-spec it as new work.
- When a ticket in this cluster asks to "ingest PR results" or similar, default to piggy-
  backing on `OrchestrationService.TryReconcileMergedReviewAsync`'s comment-based detection
  rather than building a parallel PR-tracking path.
- When a ticket cites `jengo-knowledge-private/proposals/2026-08-jengo-agi-developer-
  identities/DESIGN.md`, verify it exists before relying on it — as of 2026-08-30 it does not,
  and the individual tickets' own Problem/Solution text is self-sufficient without it.
