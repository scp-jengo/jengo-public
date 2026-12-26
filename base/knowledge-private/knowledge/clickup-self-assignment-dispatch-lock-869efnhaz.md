---
title: Session-lifetime ClickUp self-assignment as a rule-based in-progress marker (jengo-agi PR #65)
source: task 869efnhaz (jengo-agi, "Assign tasks to Jengo's own ClickUp user while an agent session is running")
type: pattern
date_integrated: 2026-08-08
tags: [clickup, jengo-agi, orchestration, dispatch, self-assignment, stale-lock]
relevance_to_jengo: the mechanism now used to make "an agent is working this" visible on the board and to recover from a crashed session without starving a task forever
---

# Session-lifetime ClickUp self-assignment as a rule-based in-progress marker

## Core Claims

1. Board state for "is an agent working this task right now" must be rule-based (enforced in
   code against ClickUp's own assignee field), not prompt-based (an agent's own claim) — motivated
   by the aug-2026 workflow research showing agents falsely claim completion in ~23% of episodes
   and violate prompt-level rules in ~38%.
2. jengo-agi (PR #65, `<github-org>/jengo-agi`, merged 2026-08-08) implements this by assigning the
   task to the ClickUp identity behind its own API token immediately before a session starts, and
   removing that assignment in the session's `finally` block on every exit path (completed, failed,
   crashed exception).
3. The dispatch filter treats an assignee that IS this resolved self-id as "we're already on it" —
   skip if a matching agent is actually `IsTaskAlreadyRunning`, but treat a self-assigned task with
   NO running agent as a stale lock (the `finally` never ran — orchestrator process was killed) and
   re-dispatch it rather than let it starve.
4. Any OTHER assignee (a real human, or self-identity unresolved) is still skipped as human-owned —
   unchanged legacy behavior.

## Key Concepts

- **Rule-based vs. prompt-based board state**: the marker lives in ClickUp's own assignee field,
  checked mechanically by the dispatch filter — not something an agent is trusted to report honestly.
- **Stale-lock recovery**: distinguishing "self-assigned + agent still running" (leave alone) from
  "self-assigned + no agent running" (crash — reclaim) is what prevents a killed orchestrator process
  from permanently orphaning a task.
- **Fail-open discipline**: every ClickUp call in this path (`GetSelfUserIdAsync`, `AddSelfAssigneeAsync`,
  `RemoveSelfAssigneeAsync`) catches its own exceptions and returns null/false rather than throwing —
  a ClickUp hiccup logs a warning and never blocks a spawn or an unassign.

## Architecture / Mechanism

- `ClickUpMonitor.GetSelfUserIdAsync()` — `GET /v2/user`, cached for the process lifetime (singleton DI).
- `ClickUpMonitor.AddSelfAssigneeAsync`/`RemoveSelfAssigneeAsync` — `PUT /v2/task/{id}` with
  `{"assignees":{"add":[id],"rem":[]}}` / the inverse.
- `AgentCoordinator.OnWorkPickedUp`/`OnWorkFinished` — new hooks wired by `OrchestrationService`,
  same idiom as the pre-existing `OnAgentCompleted`. Pickup fires before the session's `Task.Run`
  wrapper starts; finish fires in that wrapper's `finally`, after the agent's own try/catch.
- Gated on `work.Type.StartsWith("ClickUpTask")` — covers `ClickUpTask_TODO`/`_REVIEW`/`_BACKLOG`/
  `_WATCHDOG`; explicitly excludes non-ClickUp work types (e.g. `whatsapp-reply`).
- `OrchestrationService.PollForWorkAsync`'s assignee-skip block and `ReconcileLoopTrackingAsync`'s
  loop-tracking sweep both resolve self-id once (cached) and count only non-self assignees as human.

## Implications for Jengo

- This is the template for any future "mark board state so parallel agents/humans don't collide"
  feature: resolve identity once, cache it, gate every dispatch/reconcile decision on
  self-vs-not-self, and make every mutating call fail open.
- See [[clickup-self-identity-is-owners-personal-account-not-a-bot-seat]] for the one real limitation
  this pattern inherits: the resolved "self" identity is the ClickUp token owner's own real account
  (the owner), not a distinct bot seat — so this mechanism cannot tell its own
  lock apart from the owner manually self-assigning the same task via the ClickUp UI. Narrow, fail-open,
  flagged to the owner on task 869efnhaz rather than blocking the merge.
- Also per the PR body: both AGI instances (dev + a client) share the same ClickUp API token, so a
  stale self-lock is indistinguishable from the OTHER instance's live session cross-instance — only
  same-instance stale locks (via `IsTaskAlreadyRunning`, which only sees this process's own agents)
  are actually recovered. Unchanged risk from before this PR, just worth remembering alongside it.

## Connections to Existing Knowledge

- [[clickup-self-identity-is-owners-personal-account-not-a-bot-seat]] — the identity-collision
  limitation this pattern inherits.
- [[jengo-agi-clickup-api-key-via-vault-credential-69]] — the credential whose identity this feature
  resolves and caches.

## Actionable Takeaways

1. When reviewing any future PR that adds a new "self" identity resolution against a shared
   credential, check whether that credential is provably distinct from any human who might act
   through the same system — don't assume a bot token implies a bot identity.
2. Reuse this hook idiom (`OnXPickedUp`/`OnXFinished` wired by the orchestration layer, called from
   the coordinator's spawn/finally) for any future session-lifetime external-system marker.
