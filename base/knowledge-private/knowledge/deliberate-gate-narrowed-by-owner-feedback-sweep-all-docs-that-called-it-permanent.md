---
title: "A gate documented as 'deliberate, do not touch' can still be legitimately narrowed by the owner's own feedback on its originating ticket — when it is, sweep every doc that called it permanent"
source: JengoWork task 2 round 3 (taskmanager repo), 2026-08-18
type: pattern
date_integrated: 2026-08-18
tags: [verify-gate, policy-change, knowledge-maintenance, jengowork, authorization]
relevance_to_jengo: "Jengo's own knowledge base actively defends deliberate safety gates against being 'fixed' as bugs (task 467's routing). That discipline is correct but has a blind spot: it can make a genuine, human-authorized policy change look like the exact thing the discipline exists to block, unless the update is swept through every doc that asserted permanence."
---

# A deliberate gate can be legitimately narrowed by owner feedback — sweep the docs when it happens

## Core Claims

1. "This gate is deliberate, confirmed via source + design doc, not a bug" and "this gate
   should now be narrowed because the owner said so" are not in tension — the first blocks an
   *agent* from unilaterally weakening a safety mechanism it wasn't authorized to touch; the
   second is the *owner* exercising exactly the authorization the first was protecting. A
   knowledge doc that only records the first without a mechanism for recording the second will
   actively mislead a future session that greps it.
2. A ticket routed to `needs input` asking "which of these two options do you want?" does not
   have to be answered ON that ticket. The decision can land as a direct comment on the
   *originating* ticket (the one that built the mechanism in the first place) instead — check
   there, not just for a reply to the specific needs-input ticket that asked the question.
3. When a systemic policy encoded in multiple knowledge docs changes, fixing the code and
   posting one comment is necessary but not sufficient — every doc that asserted the old
   behavior as global/permanent needs a dated update section, or the next session that greps
   for "is X blocked" will read the stale claim as still current and either (a) wrongly refuse
   to use the newly-allowed path, or (b) wrongly re-litigate the now-settled narrower gate as
   still fully deliberate and untouchable.

## Key Concepts

- **Originating ticket vs. asking ticket**: the ticket that built a mechanism (here, JengoWork
  task 2, board 1) is a standing place a policy question about that mechanism can get answered,
  independent of whichever later ticket (here, task 467, board 6) raised the question and got
  deferred to `needs input`. A "the owner hasn't replied yet" read of the asking ticket alone
  can miss that the reply already happened elsewhere.
- **Doc-permanence assertion**: language like "not a bug, deliberate, confirmed via source" is
  true at the time it's written but is a claim about *current* behavior, not an immutable fact
  about the system's design. Every such claim needs to be revisitable.

## Architecture / Mechanism

Concretely, on `taskmanager` (JengoWork board 1) task 2:

- Round 1/2 (2026-08-08 to 2026-08-12) shipped `LaneKinds.HumanOnly = {Testing, Done, Closed}`
  per `docs/verify-gate-design.md`'s table, reviewed and approved, task moved to `testing`.
- Multiple knowledge docs then documented this as a deliberate, global, cross-board gate,
  correctly warning agents not to try to route around it
  ([[jengowork-agent-testing-lane-gate-blocks-status-put-globally]],
  `jengowork-testing-status-server-blocked-review-is-ceiling.md`).
- 2026-08-18, task 467 (board 6) reported the `feedback`-fallback symptom as a bug and asked
  for it to be reverted. Refinement correctly identified this as the same deliberate gate and
  routed to `needs input`, naming the two options (keep vs. relax, and for which scope) rather
  than deciding unilaterally
  ([[refinement-verify-gate-source-before-treating-deliberate-feature-as-bug-467]]).
- Same day, the owner answered — not on task 467, but directly on task 2 itself: "the testing
  lane should not be included in the verifygate, only the done and closed are." Status had been
  reverted from `testing` back to `todo` for the answer to be actioned.
- This session narrowed `LaneKinds.HumanOnly` to `{Done, Closed}`, updated the two
  `VerifyGateService` gate messages, `docs/verify-gate-design.md`, the seeded-board comments in
  `BoardsController.cs` (which had a genuine internal inconsistency: the "review" lane's own
  `AutomationInstructions` already told agents to move a task to testing themselves — the old
  gate silently made its own documented workflow impossible), and the test suite. Pushed
  straight to `main` (repo convention, no PR), then swept all three affected knowledge docs
  with dated update sections rather than leaving them describing stale behavior.

## Implications for Jengo

- Before treating a `needs input`/policy-deferred ticket as still unresolved, check the
  *originating* ticket for the mechanism in question, not only the asking ticket's own comment
  thread — a decision can land on either.
- When implementing an owner's narrowing/relaxing of a previously-defended gate: fix the code,
  update the tests, AND grep the knowledge base for every doc that asserted the old behavior as
  permanent/global — each needs a dated update, not a rewrite (the history of why it was
  defensible before is still useful context for the next reader).
- Resist the symmetric temptation in the other direction too: a narrowing on one specific axis
  (testing) is not evidence the whole gate is now up for negotiation — done/closed remain
  exactly as defended as before, and a future "can I also get done unblocked" request still
  needs the same owner-decision discipline task 467 applied, not an inference from this
  precedent that the gate is now generally soft.
- Don't cascade the change into adjacent systems (here: `jengo-agi`'s `AgentCoordinator.cs`
  prompt text, which still tells agents testing/done/closed are uniformly blocked) before the
  underlying fix is confirmed *live*, not just merged — see the deploy-status caveat in
  [[jengowork-agent-testing-lane-gate-blocks-status-put-globally]]'s update. Two independently
  drifting deploy pipelines (taskmanager's hourly build agent, jengo-agi's own documented
  restart-lag) make "merged" and "live" different facts that need separate verification.

## Connections to Existing Knowledge

- [[jengowork-agent-testing-lane-gate-blocks-status-put-globally]] — updated with the deploy
  status and the "what does NOT change" scope of this narrowing
- `jengowork-testing-status-server-blocked-review-is-ceiling.md` — updated with the same
- [[refinement-verify-gate-source-before-treating-deliberate-feature-as-bug-467]] — updated
  to close the loop: the deferred decision it asked for arrived, on a different ticket
- [[gate-the-classifier-not-just-the-consumer-869-taskmanager-task2]] — the round-2 producer-
  side lesson from the same task; this is the round-3 continuation, a policy-scope lesson
  rather than an implementation-completeness one

## Actionable Takeaways

- When a `needs input` ticket asks the owner to choose between documented options for a
  mechanism, periodically re-check the mechanism's *originating* ticket for a direct answer,
  not just the asking ticket's own thread.
- When a systemic gate's scope changes, treat "sweep every knowledge doc that claimed the old
  scope was permanent" as part of the deliverable, same priority as the code fix itself — not
  an optional follow-up.
