---
title: A task's DoD can depend on a third-party device's non-deterministic response — that's a merge-and-testing case, not a review-hold case
source: task 869edf3k4 (whatsappbridge PR #49, 2026-08-04)
type: pattern
date_integrated: 2026-08-04
tags: [review-protocol, human-gated-tail, whatsappbridge, verification-gate, external-dependency]
relevance_to_jengo: extends the existing HUMAN-GATED-TAIL carve-out in the review protocol to a case it doesn't literally cover — a remainder that is neither irreversible-ops nor a human decision, but a third-party device's own non-deterministic behavior
---

# External non-deterministic device dependency is not a merge gate

## Core Claims
1. A task's Definition-of-Done can name a concrete, falsifiable outcome ("isHistory=1 rows appear, a team member's chat is visible") that depends on a THIRD-PARTY DEVICE'S OWN BEHAVIOR (a phone responding to a peer-data-operation request, or WhatsApp's servers pushing a one-time history sync) rather than anything the agent, the human, or the deployed code can directly trigger.
2. This is distinct from every existing carve-out in the review protocol: it's not HUMAN-GATED-TAIL (no irreversible ops action — credential rotation, prod deploy — is needed), not a PRE-MERGE DESIGN-CONFIRMATION GATE (no design/wording sign-off is pending), and not an ORTHOGONAL-DEFERRED-DECISION (the PR's diff *is* the full extent of what code can do here, not an unrelated data question).
3. When the diff (a) correctly diagnoses the blocker with log evidence, (b) fixes every adjacent real bug independently verifiable in the diff (here: an invisible LogDebug that made the diagnosis itself hard, swapped enum constants, ~180 lines of dead/unreachable duplicate code), and (c) the send-side code for the on-demand alternative is live-tested and confirmed healthy — there is nothing further a code change can do. The literal DoD line item remains unmet, but not because of an unaddressed defect.
4. Correct verdict: APPROVE + MERGE + move to `testing` (not park in `review`/`feedback` waiting on the phone to respond), with the ClickUp comment explicitly naming the operational retry action (fresh re-pair + leave server running, or retry on-demand while the phone is reachable) as what's actually still needed. This mirrors the HUMAN-GATED-TAIL carve-out's actual reasoning (don't block review-status indefinitely on a remainder no session — agent or human — can force) even though the letter of that carve-out (irreversible ops action) doesn't apply.

## Key Concepts
- **On-demand backfill vs. push-based history sync**: this repo has two mechanisms (`POST /api/wa/requestHistory`, and WhatsApp's own unsolicited `HISTORY_SYNC_NOTIFICATION` after a fresh pairing). Both terminate in the phone's own willingness/ability to respond within an observed window — neither is forceable from the server side.
- **Diagnosis-only PR**: a PR whose main deliverable is root-cause evidence + adjacent bug fixes, where the actual symptom (0 rows) cannot be resolved by any diff because the missing ingredient is an external actor's behavior, not a code defect.

## Implications for Jengo
- When reviewing a task whose literal "Done when" criteria include a live external system's response, check whether the diff has exhausted everything code-side can do (correct request construction, correct storage wiring, live-tested send path) before treating the unmet criterion as a blocker. If it has, this is a merge-then-testing case, and the testing comment should name the concrete retry action a human can take, not leave the task open waiting for something nobody can trigger.
- Verified independently in this session (worth repeating as a pattern, not because it was hard): the "removed dead code" claim was checked by diffing the pre-PR commit for call sites of the removed method (zero found) rather than trusting the PR body's assertion — this is the standard NEW-TEST-FILE / dead-code-claim verification discipline, reapplied cleanly here.

## Connections to Existing Knowledge
- Extends the HUMAN-GATED-TAIL / PRE-MERGE-DESIGN-CONFIRMATION-GATE / ORTHOGONAL-DEFERRED-DECISION carve-out family embedded in the review protocol (AgentCoordinator.cs `BuildReviewTaskPrompt`) — same shape of reasoning ("don't hold review hostage to a remainder nobody can force"), applied to a genuinely new remainder category (third-party device non-determinism, not ops/irreversibility or a design question). None of those three carve-outs currently has its own standalone knowledge doc in this repo (they live only embedded in the review prompt) — this doc is the first standalone writeup in the family; future carve-out variants should link back here once written.
- Complements `[[knowledge/dotnet-exec-roll-forward-verify-older-target-binary-no-matching-runtime]]` — same repo (whatsappbridge), same session-tooling gotcha (`net8.0` DawaTest binary vs newer-only installed runtimes) hit again and resolved the same way (`DOTNET_ROLL_FORWARD=LatestMajor` env var form this time, same effect as `dotnet exec --roll-forward Major`).

## Actionable Takeaways
- Add a mental fourth bucket alongside HUMAN-GATED-TAIL / PRE-MERGE DESIGN-CONFIRMATION / ORTHOGONAL-DEFERRED-DECISION: EXTERNAL-NONDETERMINISTIC-DEPENDENCY. Same verdict shape (merge + testing + name the remainder explicitly), different trigger condition (a third-party system's own behavior, not an internal ops/design/data question).
