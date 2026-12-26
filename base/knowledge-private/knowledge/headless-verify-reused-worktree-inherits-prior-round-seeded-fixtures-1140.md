---
title: A reused review-round worktree's persistent dev DB already holds prior rounds' seeded test fixtures — check before creating new ones
source: JengoWork task 1140 (TaskManager), round 3, 2026-09-02
type: pattern
date_integrated: 2026-09-02
tags: [playwright, headless-verification, taskmanager, worktree-reuse, testing]
relevance_to_jengo: sibling insight to headless-verify-playwright-idempotency-persistent-dev-db-1141.md — same root cause (persistent dev DB in a reused worktree), opposite lesson (this time the leftover state is an asset, not a trap)
---

# A reused review-round worktree's persistent dev DB already holds prior rounds' seeded test fixtures

## Core Claims
1. A task that goes through multiple CHANGES-REQUESTED review rounds keeps the SAME worktree
   directory across rounds (e.g. `C:/projects/taskmanager-1140` for every round of task 1140) —
   the branch is checked out once and reused, not recreated per round.
2. Because the dev-bypass SQLite DB in that worktree is never wiped between rounds (same
   mechanism as `headless-verify-playwright-idempotency-persistent-dev-db-1141.md`), any board/
   task a PRIOR round's agent seeded specifically to exercise the feature under test is still
   there, fully intact, when a LATER round picks the same worktree back up.
3. On task 1140 round 3, a `GET /api/boards/1/items` call (made before creating any new test
   data) surfaced a task named "Popup check task" — `effort: null`, sitting in swimlane id 3
   (`laneKind: "refinement"`) — exactly the precondition round 3's fix needed to verify (an
   unestimated task in a refinement lane, used to trigger the leaving-refinement gate). A
   sibling task "Gate check task" with `effort: 5` in an `inprogress` lane was also present,
   apparently left from an earlier round's "gate clears once Effort is set" check. Neither was
   named or referenced anywhere in the ClickUp comments or AGENT_PROGRESS.md — they were only
   discoverable by actually querying the running app's API.

## Key Concepts
- **Round-persistent worktree**: the per-task worktree directory that a review-round-based
  workflow (open PR → CHANGES REQUESTED → fix → re-review → ...) keeps reusing, as opposed to a
  fresh worktree per attempt.
- **Fixture archaeology**: querying a reused environment's live API/DB for pre-existing test
  data before writing new seed calls, on the theory that a prior round already built what you
  need.

## Architecture / Mechanism
Each review round's Playwright verification pass needs realistic precondition data (a task with
a specific field unset, sitting in a specific lane kind). Rather than throwing that data away
after the round, or the round after re-deriving it from scratch, it just sits in
`TaskManager.Api/*.db` (gitignored, never committed) for as long as the worktree itself
survives. This session only needed to create ONE new thing (a second board, to exercise the
"move to a different board" trigger this round's fix specifically targets) — the base
precondition (an unestimated task in a refinement lane) was already sitting there from a
previous round's setup.

## Implications for Jengo
Before writing a `POST /api/boards` + `POST /api/items` + manual field-setting sequence to build
verification fixtures in a review-round worktree, `GET` the existing boards/swimlanes/items
first. If a matching fixture already exists (right lane kind, right null/non-null field state),
reuse it directly instead of re-seeding — saves a handful of setup calls and avoids leaving
behind yet another near-duplicate test board for the NEXT round to wade through. Conversely,
when reading a live GET response during a review-round session, don't assume every board/task
returned belongs to the CURRENT round's context — a `date_created` far earlier than "just now"
plus a device-testing-shaped name ("Popup check task", "Gate check task", "GateTest" board) is a
strong signal it's a previous round's leftover fixture, not stray unrelated user data to be
puzzled over or cleaned up.

## Connections to Existing Knowledge
Sibling to `headless-verify-playwright-idempotency-persistent-dev-db-1141.md` (same task family,
one task earlier, same day) — that entry warns the persistent DB can produce a false-negative
test result (asserting a fixed literal that a prior run already wrote); this entry is the
positive mirror — the same persistence is a shortcut when the fixture you need happens to match
what a prior round already built. Both stem from the same underlying fact: this repo's
dev-bypass SQLite DB is never wiped between `dotnet run` invocations in a given worktree.

## Actionable Takeaways
- In any multi-round review-fix workflow with a reused worktree, run a cheap read (`GET` the
  relevant list/board/items endpoint) before seeding verification fixtures — a matching one from
  an earlier round may already exist.
- Don't delete or "clean up" unfamiliar-looking dev-DB rows found this way without checking
  whether they're intentional fixtures from a prior round — they may be exactly what unblocks
  the current round's verification with zero setup.
