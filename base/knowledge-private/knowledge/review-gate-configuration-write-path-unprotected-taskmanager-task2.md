---
title: A permission gate's own configuration write-path can be unprotected against the actor it constrains
source: JengoWork task 2 (taskmanager repo, commit 3271a62) — verify-gate step 1 review
type: pattern
date_integrated: 2026-08-12
tags: [code-review, security, gate-bypass, taskmanager, authorization]
relevance_to_jengo: Jengo runs dozens of these review passes per week across many repos; this is a new numbered-check-shaped pattern that generalizes past this one task.
---

# Gate-configuration write-path left open to the actor the gate constrains

## Core Claims

1. A server-side gate that decides "may actor X do Y" by reading a data attribute (a role, a
   flag, a classification) is only as strong as the write-path that sets that attribute.
2. A PR can correctly gate every *transition* endpoint (move/create/update into a protected
   state) while leaving the *configuration* endpoint that assigns the protected label
   completely open to the same actor class the gate exists to constrain — because the
   config endpoint pre-dates the PR and reviewing "does every mutator check the gate" never
   asks "can the actor rewrite the gate's own input first."
3. This is invisible to a diff-only read: the vulnerable endpoint (a board-configuration endpoint) is untouched by the PR, exactly like the
   STATE-ENABLING CHECK and INHERITED-HUMAN-GATE-LABEL patterns already in Jengo's review
   protocol — but the mechanism is different: it's not a newly-reachable state, it's an
   old, ordinary "board owner configures their board" endpoint that was never a security
   boundary until a later PR made one of its fields security-relevant.

## Key Concepts

- **verify-gate step 1** (taskmanager): `Swimlane.LaneKind` classifies a lane
  (intake/refinement/ready/inprogress/review/testing/done/closed) independent of its
  free-form `Name`. A server-side check (`VerifyGateService.CheckTargetLane`) blocks any
  `IsAgent`-flagged user from moving or creating a WorkItem directly into a
  testing/done/closed-kind lane, across all 5 mutators that can place a WorkItem in a lane.
- **The gap**: the pre-existing board-configuration endpoints (gated only by ordinary board
  membership, which every working agent already has) accepted an arbitrary lane-kind value from the
  request body with no actor check. An agent could first reclassify the protected lane as an
  ordinary one, then move or create items through the now-correctly-gated mutators (which saw an
  unprotected lane kind and allowed it): a full, silent bypass of the entire feature, using tooling
  every agent already has legitimate access to.
- One file in the SAME PR even documents the security-sensitivity of `LaneKind` in a comment
  (a templates controller: "Templates don't capture LaneKind (a security-relevant
  gate assignment, not a layout preference)") — the implementer clearly understood the
  distinction in one place but didn't carry it through to the actual write endpoint.

## Key Relations

- Gate-on-attribute-read requires gate-on-attribute-write, or the read-side gate is
  decorative for any actor who can also reach the write side.
- "Every mutator of the PROTECTED RESOURCE is gated" (true here — WorkItems
  Create/Move/Transition, ClickUp-v2 CreateTask/UpdateTask, all correctly check
  `IsAgentUser`) is a different, narrower claim than "every mutator of the GATE'S OWN INPUT
  is gated" (false here) — a thorough review must check both, and the second is easy to
  skip because it usually lives in a file the PR never touches.

## Architecture / Mechanism

Reproduced live (not just read from code) with a throwaway integration test added temporarily to the
gate's test class (added, run, then discarded before finishing review, never left in the PR): as the
constrained actor, first rewrite the lane's classification via the configuration endpoint (200 OK, no
check at all), then move an item into that lane (200 OK, should have been 403). The same agent
account this session authenticated as already had board access on the live board the task itself lived on,
so the bypass was not hypothetical.

## Implications for Jengo

When reviewing any PR that adds a permission/verify/approval gate keyed off a data
attribute:
1. Find every endpoint that WRITES that attribute, not just every endpoint that READS it
   to make a decision — grep the property name across the whole controller layer, not just
   the files the PR's diff touches.
2. For each write site, ask: can the actor class the gate exists to constrain also reach
   this write endpoint through its OWN ordinary, legitimate permissions (not a privilege
   escalation — just its normal working access)? If yes and there's no actor check on the
   write, the gate is bypassable and this is a CHANGES REQUESTED finding, not a nitpick.
3. Verify live with a throwaway test exercising exactly this sequence (write the attribute
   as the constrained actor, then attempt the gated action) rather than trusting a static
   read — the write endpoint's lack of a check is easy to overlook by eye since it never
   appears in the "does the gate function get called everywhere" grep.

This generalizes the existing API-KEY-BRIDGE-ROLE-NOT-VERIFIED and
PARALLEL-IMPLEMENTATION-PATH-UNGATED checks (see `zero-tolerance.md`/task-prompt review
checklist) to a THIRD shape: not "wrong claim checked" or "second implementation path
missed" but "the gate's own configuration surface was never brought inside the gate."

## Connections to Existing Knowledge

- `[[taskmanager-verify-gate-step1-task2-review]]` — the implementation-session memory for
  this same task; that session correctly swept all 5 WorkItem-lane mutators but never
  considered the LaneKind-assignment endpoint itself as part of the attack surface.
- `[[review-api-key-bridge-role-not-verified-869ebn59q]]` and
  `[[review-parallel-implementation-path-ungated-869ebn59q]]` (a client-platform) — same
  family: a correctly-built gate coexisting with an unguarded sibling path to the same
  outcome, caught only by treating "how would an ordinary actor try to get around this"
  as a first-class review question, not by re-reading the gate's own code more carefully.

## Actionable Takeaways

- Add this as a standing review question for any future gate/permission-system PR review,
  in any repo: "does the actor being constrained have write access to the field the gate
  reads?" — check this even when (especially when) the PR's own diff never touches the
  write endpoint, since that's exactly the situation where it's easiest to miss.
