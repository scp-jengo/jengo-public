---
title: "Gate the classifier, not just the consumer: a permission gate keyed on a derived field must also protect the endpoint that sets that field"
source: JengoWork task 2 (taskmanager repo), round-2 review, 2026-08-12
type: pattern
date_integrated: 2026-08-12
tags: [security, authorization, code-review, verify-gate, permission-design]
relevance_to_jengo: "Jengo builds and reviews permission gates constantly (role gates, agent-vs-human gates, ownership checks). This pattern is the single most common way such a gate gets silently defeated, and it recurred inside Jengo's own task-management infrastructure."
---

# Gate the classifier, not just the consumer

## Core Claims

1. When an authorization gate decides based on a *derived/classification* field on
   some entity (not the entity's raw identity), the gate must be enforced at BOTH
   the read site (where the field is consumed to allow/deny an action) AND every
   write site (where the field's value is set or changed) — protecting only the
   read site leaves the classification itself unprotected, and an actor who can't
   pass the gate directly can instead relabel their way past it.
2. This class of bug is easy to miss in review because the write site (a config
   CRUD endpoint) and the read site (a business-logic endpoint) usually live in
   different files, get built at different times, and read as unrelated concerns —
   "add a LaneKind column + a move-endpoint check" and "the existing swimlane CRUD
   already validates LaneKind is a known value" both look complete in isolation.
3. A validation check ("is this a known enum value?") is not an authorization
   check ("is this caller allowed to set this value?"). The two are easy to
   conflate because they sit in the same `if` block, but they answer different
   questions.

## Key Concepts

- **Classifier field**: a field whose only purpose is to tell OTHER code what an
  entity means (here: `Swimlane.LaneKind` — "this lane, regardless of its
  free-form Name, counts as testing/done/closed for gating purposes").
- **Consumer site**: the code path that reads the classifier to make an
  allow/deny decision (here: `VerifyGateService.CheckTargetLane`, called from
  every WorkItem create/move/transition endpoint).
- **Producer site**: the code path that writes the classifier's value (here:
  `BoardsController.AddSwimlane`/`UpdateSwimlane`).

## Architecture / Mechanism

Concretely, on JengoWork task 2 (`taskmanager` repo, `docs/verify-gate-design.md`
build order item 1):

- Round 1 shipped `Swimlane.LaneKind` + `User.IsAgent` + `VerifyGateService
  .CheckTargetLane(toLane, actorIsAgent)`, wired into all 5 places a WorkItem can
  land in a lane (`WorkItemsController.Create`/`Move`, `ClickUpV2Controller
  .CreateTask`/`UpdateTask`, `TasksController.Transition`). This is the consumer
  side — thorough, all 5 mutators covered (see [[taskmanager-verify-gate-step1-task2-review]]
  for the "grep every write site, not just the one the design doc's prose names"
  lesson that already applied to *this* set).
- Round-1 review found the producer side was wide open: `BoardsController
  .AddSwimlane`/`UpdateSwimlane` (the ordinary swimlane-config endpoints every
  board-access user can call) validated `LaneKind` was one of the known enum
  values, but never checked WHO was setting it. An agent could `PUT
  /api/boards/{id}/swimlanes/{laneId}` with `laneKind: "none"` on the `testing`
  lane, then move/create WorkItems into it freely — the consumer-side gate reads
  the now-defanged `LaneKind` and sees nothing to block.
- Round 2 (this task) added `VerifyGateService.CheckLaneKindWrite(currentKind,
  requestedKind, actorIsAgent)`: an agent write is rejected if it touches a
  human-only kind on EITHER side of the change (stripping `testing`/`done`/
  `closed` away, or setting a lane straight to one of those kinds). Wired into
  both `AddSwimlane` and `UpdateSwimlane` with the same 403 + audit-log pattern
  the consumer-side gate already used.

## Implications for Jengo

- When reviewing or building a permission gate that reads ANY field to decide
  access (role, kind, status, exempt-flag, ownership-marker), the review checklist
  is not just "does the enforcement point cover every consumer/read site" (the
  lesson from round 1) — it's ALSO "does every endpoint that can WRITE this field
  check who's writing it." Two separate sweeps, not one.
- `docs/verify-gate-design.md` itself already anticipated this for a sibling
  field: `WorkItem.VerifyExempt` is explicitly called out as "human-settable
  only." `Swimlane.LaneKind` didn't get the same explicit callout in the design
  doc's prose, and that's exactly where the gap appeared. When writing or
  reviewing a design doc for a new gate, any field the gate keys off should get
  an explicit "who may set this" line, not just a "what values are valid" line —
  the latter reads as complete but only answers the validation question.
  Build order items 2-3 (`VerificationCheck.Required`, `ReviewApproval.Verdict`)
  in the same design doc are the next places this exact class of gap can recur —
  worth an explicit producer-side check when those ship.
- Symmetric point for future gate reviews outside this repo: a client Insights'
  various role gates (registry verification-level, prompts admin gate, admin
  dashboard gate — see memory) all key off a role/flag read at one or a few
  consumer sites. Before treating one of those as closed, check whether the
  flag/role assignment ITSELF has a producer-side endpoint an under-privileged
  actor could reach.

## Connections to Existing Knowledge

- [[taskmanager-verify-gate-step1-task2-review]] (memory) — round-1 "grep every
  consumer site" lesson; this document is the round-2 continuation, "grep every
  producer site" too.
- `docs/verify-gate-design.md` (taskmanager repo) — the design doc this
  implements; its `VerifyExempt` callout is the positive example of stating
  producer-side ownership explicitly up front.

## Actionable Takeaways

- When reviewing any new authorization gate: explicitly ask and answer, in the
  review comment or design doc, "what endpoint can write the field this gate
  reads, and does THAT endpoint check the actor too?" — don't stop at confirming
  every consumer site is covered.
- When designing a gate keyed on a classifier field, write down who may set the
  field right next to the field's definition (not just its valid-values set),
  the same way `VerifyExempt`'s design already does.
