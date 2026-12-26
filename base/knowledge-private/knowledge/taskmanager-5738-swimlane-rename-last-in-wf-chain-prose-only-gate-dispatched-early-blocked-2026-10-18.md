# TaskManager 5738 - swimlane rename is the LAST step of the WF chain; its start gate is prose-only, so the dispatcher sent it early (2026-10-18)

## What happened
Task 5738 (rename board 3 lanes + seeding template to phase-prefixed canonical names) was dispatched as TODO from the
`schedule backlog` lane. Its description says "start only when WF-1..WF-5 are merged". Checked live against
origin/develop that evening:

- WF-1 (5805) merged #515, WF-2 (5806) merged #522, WF-9 (5812) merged #517
- WF-3 (5807) PR #523 open as draft, WF-4 (5808) and WF-5 (5809) had no PR at all
- develop still resolves the sprint carry-over lane and the DoR/DoD seeds by the lane NAME "planned"
  (SprintsController, Entities.cs comments) - the name-based fences WF-4 is meant to replace

The task's `dependencies` array was `null`: the gate lived only in the description. The orchestrator only honours the
formal array, so nothing stopped the dispatch.

## Decision
Posted one comment (predecessor table with title links), then `blocked`. Did not do the "independent" parts first:
the description fixes the migration order (phase rows + backlog lanes first, ready-typing last, because the #5802
sweep drains a ready-typed lane within one interval) and renaming refined/planned/todo needs an admin override
(#5354) until WF-4 lands. Board 3 is also the live board the pipeline itself runs on.

## Reuse (restart plan for whoever picks it up after WF-3/4/5 merge)
1. Re-inventory board 3 live (GET board/statuses + phases) - `scripts/configure_board3_lane_types.py` references lane ids
   1627/1636-1641 that no longer exist, and board 3 still holds two ancient WorkflowPhase rows (Prioritize/10,
   Schedule/20, phaseType `custom`) that the WF-1 backfill skipped. Replace or complete them, do not assume normalised.
2. Use the atomic workflow PUT from WF-9 (PR #517) instead of the old script.
3. Order inside the migration: all phase rows and backlog lanes first, ready lanes typed last, ideally while empty.
4. Template change and board 3 change go in the same PR; Deploy phases off on board 3 (per-board config, #5405).
5. Naming authority: epic 5403 comments 27158 + 27166 plus task comment 28336 (execute/review/testing/deploy are separate
   phases). Open call from the description itself: lane names carry the phase prefix ("prioritize backlog").

## Lesson
A hard sequencing gate written only in prose is invisible to the dispatcher. When a task is meant to run last in a chain,
set the formal `dependencies` (type 1) on it at refinement time. Not done here: changing the dependency graph was outside
this task's scope; suggested to the next refiner.

Related: `taskmanager-5812-wf9-atomic-workflow-put-approved-per-child-gate-misses-parent-retype-concurrent-coordinator-review.md`,
`taskmanager-5819-phase3-e2e-red-was-stagelane-vocabulary-reuse-plus-board3-merged-review-ends-in-feedback-deploy-wait.md`,
`tool-posts-comment-then-moves-to-needs-input-fails-input-summary-gate-fake-server-always-200-5030.md` (the `blocked`
move also needs the `**What I need from you:**` line first - hit again here, one extra 422 round trip).

Environment note: C: had 101 MB free at the time (a full clone of this repo failed with "invalid index-pack output");
a blob-filtered sparse clone worked.
