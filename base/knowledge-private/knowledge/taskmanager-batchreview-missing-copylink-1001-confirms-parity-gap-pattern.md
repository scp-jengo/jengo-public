---
title: TaskManager BatchReview missed the task-463 copy-link fix - confirms a 3-way surface parity gap, not just 2-way
source: JengoWork task 1001 refinement (board 1), 2026-08-30
type: pattern
date_integrated: 2026-08-30
tags: [taskmanager, jengowork, batch-review, task-editor, ui-parity, refinement]
relevance_to_jengo: extends an existing predicted pattern with a confirmed third instance;
  narrows where to look next time a TaskManager UI feature request says "still missing" in one
  of its three single-task detail surfaces
---

# BatchReview never got the copy-link button TaskEditor got in task 463

## Core Claim

Task 463 ("show the task's shareable URL") was implemented in commit `8e027ec` — but only in
`frontend/src/TaskEditor.tsx` (the fullscreen editor opened by clicking a card in the normal
Kanban board). `frontend/src/BatchReview.tsx` (the fullscreen "Start review batch" screen,
opened from the All Tasks list) has its own separate header (`<header className="batch-header">`,
no shared component) and never got the same `copyLink`/`linkCopied` pattern. Task 1001 reported
exactly this: "when i open a task in batch review mode ... i still want to see a url ... i can
copy paste". Confirmed live in the code (2026-08-30): `TaskEditor.tsx` lines ~250-256/269 have
`copyLink`/the button; `BatchReview.tsx`'s header (lines 126-137) has Previous/Next/Close only.

## Generalized pattern (upgrade from 2-way to 3-way)

`jengowork-board1-mixes-jengoagi-meta-and-taskmanager-ui-tickets-task469.md` already documented a
2-way version of this ("TaskEditor.tsx's fullscreen view is missing an affordance that
BoardView.tsx's normal Kanban view already has" — tasks 462, 463, 469). Task 1001 shows the same
failure mode has a THIRD independent surface: TaskManager has (at least) three places a human
looks at one task in detail — `BoardView`'s inline card/`Lane`, `TaskEditor.tsx` (fullscreen,
from a card click), and `BatchReview.tsx` (fullscreen, from a review batch) — each with its own
hand-rolled header/body, no shared component between any of the three. A feature added to any one
of them is not automatically present in the other two; there is no compile-time or structural
guarantee of parity.

## Implications for Jengo

- On any future "I still don't see X" ticket about TaskManager where X was already implemented
  somewhere in the app, check ALL THREE surfaces (`BoardView`/`Lane`, `TaskEditor.tsx`,
  `BatchReview.tsx`) for the feature before assuming it's a fresh gap — grep the feature's own
  implementation (e.g. `copyLink`, `pushState`, a specific button label) across all three files
  first; whichever file it's missing from is the real scope.
- When implementing a new single-task detail affordance in this repo, proactively check whether
  it belongs in more than one of these three surfaces, rather than only wiring the one the
  originating ticket happened to name.

## Connections to Existing Knowledge

- `jengowork-board1-mixes-jengoagi-meta-and-taskmanager-ui-tickets-task469.md` — the original
  2-way (BoardView vs TaskEditor) version of this pattern; this doc upgrades it to 3-way.
- `taskmanager-task-url-never-shown-or-updated-463.md` — original task 463 fix, TaskEditor-only.
- `refinement-jengowork-taskmanager-list-repo-mapping-gap.md` — repo location/convention
  (`C:\projects\taskmanager`, `<github-org>/taskmanager`, commits straight to `main`, no PR).

## Outcome (refinement, this session)

Task 1001 refined with Problem/Solution/Done-when/How-to-test/How-to-review/Technical notes
naming the exact mirror fix (copy `TaskEditor.tsx`'s `copyLink`/`linkCopied` pattern into
`BatchReview.tsx`'s header, using `detail.task.boardId`/`detail.task.id` in place of
`item.boardId`/`item.id`). Moved to `refined` — no open decision, single well-scoped repo mirror.
