---
title: TaskManager BoardView board-total task count is deliberately unfiltered while per-swimlane lane-count badges are filtered
source: JengoWork task 3507 (board 3, "Show a total task count next to the board title") — review session
type: pattern
date_integrated: 2026-09-16
tags: [taskmanager, jengowork, boardview, filters, review]
relevance_to_jengo: a future task touching BoardView.tsx's header/lane counts, or a reviewer asserting "the header total must equal the sum of the lane badges", needs to know this equality only holds when no board filter is active
---

# TaskManager BoardView: header task-count total is unfiltered; lane-count badges are filtered

## Core Claims

1. `BoardView.tsx` holds two different item collections derived from the same `items` state:
   `visibleItems` (a `useMemo` applying `meMode`/`filterPriority`/`filterAssignee`/`filterText`)
   feeds `itemsByLane`, which every per-swimlane `lane-count` badge reads (`Lane` sub-component,
   `items={itemsByLane.get(lane.id) ?? []}`). Task 3507's new board-title count (PR #110) reads
   raw `items.length` instead — deliberately bypassing the filter.
2. This means the two numbers only agree when no filter is active. With `meMode`/a priority
   filter/an assignee filter/a text search on, the header total (all tasks) and the sum of the
   visible lane badges (filtered subset) diverge by design.
3. This is the RIGHT call for task 3507's own explicit acceptance criterion — "the count equals
   the sum of every swimlane's task count on that board (**no tasks excluded**)" — a plain
   English reading of "no tasks excluded" rules out a header total that shrinks under a filter.
   The task's own "How to test" section only exercises the no-filter case, so the tension between
   "always show every task" and "match the (filtered) lane badges" never had to be resolved by a
   human; the unfiltered choice satisfies the more explicit of the two bullets.

## Implications for Jengo

- Don't assume "header total == sum of lane badges" as an invariant when reviewing/testing any
  future BoardView change that touches counts — it only holds with every filter cleared.
- If a future task explicitly wants the header total to track the ACTIVE filter (e.g. "show how
  many tasks match my current filter"), that's a real, distinct requirement from this one and
  would need to read `visibleItems.length`, not `items.length` — don't conflate the two asks.

## Connections to Existing Knowledge

- [[taskmanager-boardview-technical-notes-stale-title-already-exists-3507]] — same task/PR,
  covers the implementer-side stale-notes finding; this doc covers a separate design-ambiguity
  finding surfaced during review of the same PR.

## Actionable Takeaways

1. When reviewing a BoardView count/total feature, check whether it reads `items` (raw) or
   `visibleItems`/`itemsByLane` (filtered) — the two diverge under any active filter, and picking
   the wrong one silently violates whichever acceptance bullet implies the other.
