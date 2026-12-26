---
title: Dispatch refusal reason (task 5355, PR <github-org>/jengo-agi#268) - record the reason where the gate refuses, key it by work id, ask the gate without auditing
source: task 5355 (JengoWork board 1, Jengo AGI), 2026-10-12
type: pattern
date_integrated: 2026-10-12
tags: [jengo-agi, dispatch, agent-identity, provider-gate, 503, audit-log, capacity]
relevance_to_jengo: a Disconnect click on the Providers page made Start Jengo answer 503 "No capacity available" for two days with zero agents running; the cause was a null return decoded by four copies of a guess chain.
---

# Why "No capacity available" was a lie, and what replaced it

**Cause:** `AgentCoordinator.SpawnAgentAsync` returned `null` for seven different reasons (duplicate run, rate limit, identity/provider gate,
auth breaker, file conflict, drain, slot cap). Four callers (`/api/test-integration`, `/api/tasks/dispatch`, `/api/transition-contracts/execute`
in Program.cs, `ToolAgentHost`) re-derived the reason afterwards from live state and fell through to "No capacity" for everything they did not
list - including the provider gate that task 4284's Disconnect had added. The 2026-10-10 incident took an SSH audit-log session to find.

## What shipped (PR #268, implementation_confidence 74)
- `Services/DispatchRefusal.cs`: code + reason + time; `FromAuthorization` is the one place the identity/provider sentences live.
- Every `return null` in `SpawnAgentAsync` goes through `RefuseDispatch(work, refusal)`; `DescribeDispatchRefusal(workId)` is the one reader.
- `AgentIdentityService.Evaluate` = the decision of `Authorize` without the audit line.
- `/api/health` has `providerGate`; the launch-site gate hands its reason to `refusalReason`.

## Decisions worth remembering
- **Key the record by work id, not a single "last refusal".** A global slot lets a concurrent dispatch's reason be read back as yours, and a
  reason from two days ago survives a reconnect. Each call clears its own entry first; entries expire after 10 min.
- **A pre-check that runs every poll must not call the auditing gate.** `Authorize` writes one audit line per call; asking it from the poller
  would add a refusal line per cycle per paused task. Split `Evaluate` (pure) from `Authorize` (+ audit); the launch site still audits once.
- **Ask about the identity the launch site will use.** A task released to the API-billed identity (task 1046) runs under the identity named by
  `ServerRunOwnershipGate`; a pre-check on the project's usual identity would stall the one task allowed to run. `CheckServerRun` is pure, so it
  can be asked twice.
- Gate order is the message order: identity/provider gate before the slot, so "provider disconnected" wins even when the cap is also hit.
- Test style that works without a project configuration: build `AgentCoordinator` with only the pool + identity service, name a non-default
  identity through `ServerRunOwnershipGate`, and occupy the single startup-gate slot with `TryAcquireSlot()` to reach the capacity branch.

## Open
- The three Program.cs endpoints and `/api/health` have no HTTP test host; after the next deploy: Disconnect, dispatch once, expect `refusalCode: provider_disconnected`.
- Behaviour change a reviewer may want to veto: revoked/deleted/unknown/not-allowed identities now pause dispatch (task untouched) instead of spawning a run the launch gate fails.

Related: [[jengo-agi-providers-connect-disabled-no-node-pty-disconnect-strands-claude-login-5011]], [[jengo-agi-5240-provider-compliance-register-pr266-gate-in-launch-gate-flag-nullable-seed-collision]], [[jengowork-todo-session-must-move-to-busy-first-review-needs-comment-after-busy-4789]] (this session hit the same todo->review 'allowed transitions' err; the score still persisted).
