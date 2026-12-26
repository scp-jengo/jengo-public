---
title: A process-wide "plane is down" window fed by a user-supplied lookup key turns a bad URL into a fail-open entitlement gate (task 4977, Knowledge PR #53)
source: JengoWork task 4977 REVIEW dispatch (four PRs: jengo-cloud-plane #25, taskmanager #282, jengo-live-meeting #102, jengo-knowledge #53), 2026-10-05
type: review-pattern
date_integrated: 2026-10-05
tags: [review, entitlements, fail-open, circuit-breaker, jengo-knowledge, jengo-cloud-workspace, security]
relevance_to_jengo: Any gate that asks a remote service per key and "fails to the last known answer" needs the key and the failure class checked; a shared breaker is only safe if a caller cannot trip it on purpose.
---

# Shared circuit-breaker + user-controlled key = attacker-controlled fail-open

## Core claim
A gate that asks a remote authority (here the cloud plane) about one key at a time, and keeps "the last known answer
during an outage", has two inputs that must not be attacker-controlled: WHICH keys it asks about, and WHAT counts as
an outage. In Jengo Knowledge (PR #53) both were.

## What the code did
- The entitlement gate kept one process-wide "plane down until" timestamp. Any failed lookup set it to now+15 s; while it
  was in the future EVERY other scope was answered `lastKnown ?? Unmanaged` without asking the plane (meant to cost one 3 s
  timeout per window instead of one per project).
- The HTTP client returned null for any non-2xx, and the plane answers 400 for a scope outside a restricted character set.
- The middleware took the scope from the raw request path (unescaped) for any signed-in non-admin caller, BEFORE the
  controller checked that the project exists and before rate limiting.
- So a single request with a malformed scope produced a 400 = "plane down" for 15 s for the whole process.

## What it broke
- A: a switched-off space the process had not asked about yet (right after a restart) read as unmanaged = allowed.
- B: a tenant switched OFF stayed ON for a user who sent one malformed request at every 15 s boundary: the refresh of
  the cached ON answer never got to run (reproduced with a fake plane in a throwaway test).
- C: every made-up scope also created a cache entry, a semaphore and a plane call that nothing evicted.
- The existing suite was green because the fake plane only ever failed wholesale, never for ONE scope.

## Why the sibling gates were fine
Work (taskmanager) and Meet use the same design but per-scope only (no global window), and their scope comes from
the database (tenant slug) or a verified session claim (IAM tenant id), not from the request. A bad scope there can at
worst mis-cache that one scope for 15 s.

## Review check (add to the entitlement/gate family)
1. Where does the lookup key come from? If it is a path segment, header or body field, is it validated against the
   same rule the remote enforces, and is the thing it names known to exist, BEFORE the remote is asked?
2. What flips the shared "down" state? Only transport errors, 5xx and 401 (secret) should; a 4xx for one key must not.
3. Does a never-seen key fall back to ALLOWED? Then the state that triggers the fallback is security-relevant, not
   just availability.
4. Probe: poison with one invalid key, then ask for a key whose real answer is "denied". Same probe with a cached
   "allowed" key and a changed real answer.

## Fix direction given on the PR
Ask the plane only about slugs that are real projects (resolve against `db.Projects` or the worker's project list); treat
an invalid or unknown slug as "not ours" (no lookup, no cache entry, controller answers 404); let only transport/5xx/401
open the global window; add regression tests shaped like probes A and B.

## Process notes from the same review
- Merging a jengo-live-meeting PR to develop deploys to production, so approved Meet PRs are held for the owner's go; the
  four 4977 PRs were left unmerged so they land together (heads unchanged = merge as-is on the next pass).
- <ci-account> repos: `gh` needs vault entry in `GH_TOKEN`, set per shell call; the default shell
  token (<ambient-account>) and `unset GH_TOKEN` both give "Bad credentials".
- Baseline for "same failures as develop": a detached `origin/develop` worktree, run only the failing classes; the 4
  taskmanager reds (ApproveWorkflowApproval, RejectWorkflowApproval, RequiresInputPolicy..., MoveBoard_blockedByDoR)
  fail there too.

## Connections
- jengo-cloud-workspace-service-entitlements-4977-enforcement-map.md (where each product can enforce, the four traps)
- jengo-cloud-workspace-service-entitlements-4977-implementation-timeout-adoption-busy-comment-gate-second-slug-hole.md (the implementation side, incl. the copy-target hole that WAS closed)

## Update 2026-10-05 (round 2 review, same task)
- Outcome: Knowledge #53 (52b846e) re-reviewed and approved (195/195 on a fresh --no-incremental build, probes A and B are in the suite and pass). Cloud plane #25, Work #282 and Knowledge #53 were squash-merged (20c844b, bbc550e, b33584e). Meet #102 is approved at 6b6f7f6 and stays held for the owner's go because a merge there is a production deploy. Task left in feedback, review_confidence 70.
- Same class, other product: Work's gate (#282) also hands a user-typed slug to the gate, but it does not escalate the way Knowledge's did. Work keeps no process-wide plane-down window (cache and lock are per service+scope), so a bad slug costs one plane call and one cache entry per distinct value and can never change another scope's answer. Rule for reviewing any entitlement gate: find the failure state shared across scopes first. Without one an unvalidated scope is a memory/traffic nit; with one it is a bypass.
- Also noted on #282, non-blocking: with the gate unconfigured a tenant user still costs one Tenants lookup per request, because the tenant slug is read before the "not configured" short-circuit.
- Merge recipe that worked for a multi-repo set with one deploy-on-merge repo: one verdict comment per PR, re-read `gh pr view --json state,headRefOid` right before each merge, `gh pr merge --squash --delete-branch --body` carrying the Jengo-Task/Jengo-Run trailers, comment on the task BEFORE the status PUT (comment gate), then status + review_confidence in one PUT.
