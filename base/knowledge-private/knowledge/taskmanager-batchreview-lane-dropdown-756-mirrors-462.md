---
title: TaskManager Batch Review missing full lane dropdown (task 756) — mirror image of task 462
source: JengoWork board 3 task 756 (backlog refinement session, 2026-08-26)
type: pattern
date_integrated: 2026-08-26
tags: [taskmanager, jengowork, clickup-refinement, ui-parity]
relevance_to_jengo: shows how a prior refinement's Technical-notes prediction pays off directly when a sibling/reverse-gap ticket appears later
---

# TaskManager Batch Review missing full lane dropdown (task 756)

## Core Claims

1. Task 462 (refined 2026-08-17, `[[taskmanager-quick-status-buttons-462-refined]]`) added
   one-click quick-transition buttons to `TaskEditor.tsx`, alongside its pre-existing full
   swimlane `<select>` dropdown. Confirmed shipped: both `changeLane()` full dropdown (~line
   308) and `quickTransitions` buttons (~line 327) are live in `TaskEditor.tsx` as of
   2026-08-26.
2. `BatchReview.tsx` has the exact opposite gap: it has the one-click "Move to:" buttons
   (`detail.transitions.map(...)`, ~line 236) but no full lane/status dropdown — a reviewer
   working through a batch can only jump to a lane in the curated `defaultTransitions`
   subset, not any lane on the board.
3. This is task 756's real content ("...need to have to buttons for moving the task to
   another lane and also the dropdown to switch status/lane") — read literally it sounds
   like both are missing, but the buttons already exist; only the dropdown is the actual gap.

## Key Concepts

- **`defaultTransitions` subset vs full lane list** — `Swimlane.defaultTransitions: number[]`
  (configured per-lane in `LaneSettings.tsx`) drives the curated one-click buttons in both
  screens. The full lane list for a board comes from `api.swimlanes(boardId)` and is what a
  full `<select>` dropdown needs.
- **BatchReview has no `lanes` prop** — unlike `TaskEditor`, which receives `lanes: Swimlane[]`
  from its parent, `BatchReview` only receives `{ batch, onClose }`. Because a review batch
  (`ReviewBatch.itemIds`) can mix tasks from different boards, the dropdown can't be fed from
  a single parent-level lanes list — it must be fetched per-task inside `loadDetail()` via
  `api.swimlanes(detail.task.boardId)`, the same place `api.comments(id)` is already fetched.

## Key Relations

- Task 462's spec → predicted this exact gap in its own Technical notes ("BatchReview
  already has one-click buttons... TaskEditor only has a dropdown") without naming it as a
  ticket. Task 756 is the human independently reporting the reverse side of the same parity
  gap, ~9 days later.
- `transition()` (BatchReview, ~line 103) already handles move + handled-tracking + batch
  advance — the new dropdown should call this same function, not duplicate it, exactly as
  462's spec told TaskEditor's new buttons to reuse `changeLane()` rather than call a
  different endpoint.

## Implications for Jengo

When refining a UI-parity ticket, check whether a **previously refined sibling ticket's
Technical notes already named the reverse gap** — grep `insights.jsonl` / memory index for
the other screen's name before re-deriving the diff from scratch. Here it cut investigation
down to: confirm 462 shipped (read `TaskEditor.tsx`), confirm `BatchReview.tsx` still lacks
the dropdown, and write the spec pointing at the same reusable pieces (`api.swimlanes`,
`transition()`).

## Connections to Existing Knowledge

- `[[taskmanager-quick-status-buttons-462-refined]]` — the sibling ticket this mirrors;
  originally predicted this exact gap.
- `[[taskmanager-fullscreen-edit-48-refined]]` — origin of `TaskEditor.tsx`'s lane-scoped
  editing model that 462 and 756 both build on.

## Actionable Takeaways

- When task 756 reaches TODO: fetch `api.swimlanes(detail.task.boardId)` inside
  `BatchReview.tsx`'s `loadDetail()`, add a `<select>` next to the existing "Move to:"
  buttons, wire its `onChange` to the existing `transition()` function.
- General pattern: a refinement session should always check whether an earlier sibling
  ticket's Technical notes already flagged the gap being refined now — it can turn a full
  code-investigation pass into a five-minute confirmation.
