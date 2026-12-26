---
title: TaskManager swimlane templates never captured LaneKind — a naive "wire Apply into board creation" would have removed the agent-move gate on every new board
source: JengoWork task 3685 (board 3, "Let users pick a swimlane template when creating a new board")
type: pattern
date_integrated: 2026-09-19
tags: [taskmanager, jengowork, verify-gate, swimlane-templates, security, stale-task-notes]
relevance_to_jengo: A structural gap in existing infrastructure that only becomes dangerous once a NEW caller reuses it for a case the original design never covered — worth checking for this pattern whenever "just reuse the existing X" looks like the whole task.
---

# TaskManager swimlane-template LaneKind gap (task 3685)

## Core Claims

1. `SwimlaneTemplatesController`'s Save/Capture/Apply flow (JengoWork task 359) deliberately
   never captured `Swimlane.LaneKind` — the field the verify-gate uses to decide whether an
   agent may move/create a WorkItem into a lane (`LaneKinds.HumanOnly` = done/closed). The
   existing doc comment said this was intentional: "a security-relevant gate assignment, not
   a layout style … Apply never sets it either way."
2. That was safe as long as Apply only ever ran against an *existing* board that already had
   its own correctly-kinded lanes (matched lanes keep their existing kind; only a brand-new
   lane name introduced by the template got the model default, `LaneKind = "none"`).
3. Task 3685 asked to wire that same Apply logic into **board creation** — a case where the
   target board starts with *zero* lanes, so *every* lane created by Apply is a "new" lane by
   that rule. Applying the existing template flow unmodified to a fresh board would have
   created all 15 default lanes (including "done" and "archive") with `LaneKind = "none"`,
   silently removing the done/closed agent-move gate — and the intake/refinement/ready
   priority-sort behavior — from every board created this way. This is a real security-shaped
   regression, not a cosmetic one, and it would not show up in a naive functional test that
   only asserts lane *names* match.
4. Fix shipped: added `LaneKind` to `SwimlaneTemplateLane` (backfills to `"none"` for
   pre-existing templates, matching their historical implicit behavior — no behavior change
   for the existing apply-to-an-existing-board flow), and had the seeded built-in "Code
   Project" template capture the real kinds from `DefaultBoardFactory.DefaultLanes` so newly
   created lanes get the correct kind. A matched/kept lane on Apply still ignores the
   template's `LaneKind` — unchanged design intent, only newly-created lanes read it.
5. Separately: the task's own "Technical notes" (usually reliable, written during refinement)
   were stale by the time TODO picked it up. They cited a bare `window.prompt()` in the dead
   `Sidebar.tsx` (see [[taskmanager-sidebar-tsx-dead-code-appsidebar-live-3396]]) and an
   "inline hardcoded lane block in `BoardsController.Create`" — but that block had *already*
   been extracted into `DefaultBoardFactory.CreateAsync` (shared with the task-3581
   provisioning flow) before this task was ever refined. The real board-creation UI is
   `App.tsx`'s `NewBoardModal`, a real dialog, not a raw prompt.

## Implications for Jengo

- **When a task says "reuse the existing X logic for a new caller," check what invariant the
  existing code relies on that the new caller might not satisfy.** Here the invariant was "a
  newly-created lane during Apply is rare/edge-case, matched lanes are the common case" — true
  for apply-to-existing-board, false for apply-during-creation. This is a general shape:
  security-relevant defaults that are safe under an implicit assumption about the caller can
  become unsafe the moment a new caller violates that assumption, with no error or test
  failure to flag it unless you specifically reason about what changed.
- **Don't trust a task's "Technical notes" file:line citations at face value even when they
  look precise and specific.** A previously-refined task can go stale between refinement and
  implementation as the codebase keeps moving (here: a mid-scope refactor that had nothing to
  do with this ticket happened to touch the exact code this ticket named). Grep/read the
  actual current code before writing anything — the Done-when acceptance criteria are the
  contract, not the technical notes' proposed implementation path.
- A machine-checkable regression test for "the default template produces identical behavior"
  should assert more than lane *names* — assert the security/behavior-relevant fields
  (`LaneKind` here) too, or the test can pass while the actual behavior regresses.

## Connections to Existing Knowledge

- [[taskmanager-sidebar-tsx-dead-code-appsidebar-live-3396]] — the stale-technical-notes half
  of this same task; AppSidebar.tsx/App.tsx are the live board-creation UI, not Sidebar.tsx.
