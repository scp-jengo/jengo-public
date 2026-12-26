---
title: A lane-transition gate must be wired into every endpoint that can change the field, not just the one the design doc names
source: JengoWork task 2 (taskmanager repo), docs/verify-gate-design.md build order item 1
type: pattern
date_integrated: 2026-08-11
tags: [taskmanager, jengowork, authorization, server-side-gate, code-review, self-referential]
relevance_to_jengo: JengoWork is the task manager this very orchestration session runs on top of — this gate now mechanically constrains Jengo's own agent account on this specific board.
---

# A lane-transition gate must be wired into every endpoint that can change the field, not just the one the design doc names

## Core Claims

1. `docs/verify-gate-design.md` (taskmanager repo) framed the rule as "an agent may NOT
   move an item into testing, done or closed lanes" — singular "move", pointing at one
   obvious endpoint (`WorkItemsController.Move`, the drag-drop handler).
2. Grepping for every mutator of `WorkItem.SwimlaneId` found **five** distinct endpoints
   that can place a WorkItem in a lane: `WorkItemsController.Create` (choose the lane at
   creation), `WorkItemsController.Move` (drag-drop), `ClickUpV2Controller.CreateTask` and
   `ClickUpV2Controller.UpdateTask` (the ClickUp-compatible API this orchestration's own
   `PUT /api/v2/task/{id}` status calls use), and `TasksController.Transition` (Batch
   Review's one-click default-transition buttons).
3. A gate that only guards the endpoint named in the design doc leaves 4 of 5 paths open —
   including the two most likely to actually be hit by an agent in practice (creating a
   task pre-marked done, and the ClickUp-v2 status PUT every existing agent tool already
   calls).
4. Creation is a distinct action from "move" but produces the identical hazard (a
   WorkItem materializes directly inside a human-only lane) and is trivial to guard with
   the same check function, using a synthetic "no prior lane" fromKind for logging.

## Key Concepts

- **Field-mutator sweep**: before wiring an authorization/business-rule gate onto a
  state-changing field, `grep` the whole controller layer for every write site of that
  field (`w.SwimlaneId = `, `item.SwimlaneId = `), not just the endpoint the task/design
  doc happens to name. A design doc's prose picks one representative verb ("move"); the
  codebase usually has more than one code path achieving the same effect.
- **Reusable single-purpose check function**: `VerifyGateService.CheckTargetLane(toLane,
  actorIsAgent)` takes only the destination lane and actor — no fromLane dependency — so
  the same one-line call composes at creation (no fromLane exists yet) and at every move
  site without duplicating the human-only-kind check five times.

## Key Relations

- A design doc's chosen verb ("move") is a *symptom description*, not a *scope boundary*
  — the actual scope is "every code path that assigns this field", which requires a code
  survey, not just re-reading the prose.
- The gate's audit table (`TransitionViolation`) needed a sentinel (`WorkItemId = 0`) for
  the create-path case specifically because "no item exists yet" doesn't fit a schema
  designed around "an existing item transitioned" — a reminder that generalizing a
  single-endpoint design to cover a sibling action can surface a small schema gap worth
  a one-line comment, not a redesign.

## Implications for Jengo

- When implementing an authorization/state-machine gate from a design doc, always run a
  field-mutator sweep across the whole codebase before considering the gate complete —
  `grep -rn "<Field> = "` (or the EF/ORM equivalent) across every controller/service,
  even when the doc's own language only names one action verb.
- **Self-referential consequence**: this specific gate lives in JengoWork, the tool this
  orchestration session itself runs on. Jengo's own zero-tolerance rule 3 ("never move
  tasks to done — maximum status = testing") was previously enforced only as a prompt-level
  convention on this board. As of this task, it is now *also* mechanically enforced
  server-side for any request authenticated as an agent (`User.IsAgent = true`, which
  Jengo's own service-account key on JengoWork carries) — moving straight to `testing` or
  `done` via `PUT /api/v2/task/{id}` now returns 403 rather than depending purely on
  Jengo choosing to follow the rule. Confirmed live: this task's own status update to
  `review` succeeded (review is not a human-only kind); a same-account attempt to jump to
  `testing`/`done` would 403.

## Connections to Existing Knowledge

- `taskmanager-first-backend-integration-test-project.md` — the `TaskManager.Api.Tests`
  project this task's tests extended.
- `worktree-allocation-must-precede-any-file-edit.md` — same worktree-first discipline
  applied before any Entities.cs edit here.
- Zero-tolerance rule 3 (never move tasks to done, max = testing) — this task adds a
  mechanical enforcement layer for the agent-actor case on the JengoWork board
  specifically; the rule itself is unchanged, only its enforcement surface grew.

## Actionable Takeaways

- Treat "the design doc says X endpoint" as a starting point for a sweep, not the final
  answer, whenever the change is a gate on a field multiple endpoints can write.
- When a check function only needs the destination state (not the transition's origin),
  keep its signature origin-agnostic so it composes at both "move" and "create" call
  sites without duplication.
