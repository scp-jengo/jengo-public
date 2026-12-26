---
title: Phase3EndToEnd red on develop = ConditionBasedAutoAdvance null-checked a shared stage vocabulary; and a merged review on board 3 cannot reach testing before deploy
source: Task 5819 review (2026-10-18, <github-org>/taskmanager PR #520 merged as 87ef9f5)
type: pattern
date_integrated: 2026-10-18
tags: [taskmanager, review, auto-advance, confidence-stages, deploy-verified-gate, feedback, jengowork-comment-encoding]
relevance_to_jengo: anyone adding a consumer of ConfidenceStages.StageOfLane, or finishing a review of a merged TaskManager PR on board 3
---

# 1. Root cause of the red Phase3EndToEnd suite

- `ConfidenceStages.StageOfLane` returns FIVE stages (prioritize, refine, execute, review, testing).
  It serves two different jobs: the advance HOLD logic (all five are real exits) and the
  condition-based SKIP added by task 5453 (only the execution stages make sense).
- `ConditionBasedAutoAdvance.EvaluateEntryAsync` only did `if (stage == null) return null;`.
  So a task entering `refinement` with `intent_confidence` 90 >= threshold 80 was advanced
  straight to the quotation backlog and the whole refine/quotation loop was skipped. 20 of 30
  Phase3EndToEnd tests plus Phase3WorkflowChain, TransitionFireAutoRetry and others went red.
- Fix (PR #520): whitelist `Execute/Review/Testing` instead of null-checking. The 5453 commit
  message and the class doc already said "todo/review/testing"; the code had drifted from them.
- Lesson: when a helper maps onto a vocabulary shared by several features, a NEW consumer must
  whitelist the members it supports. A null-check silently opts in every member added or already
  present. Read the helper's switch, not just its name.
- Test output tell: `Expected: 772 / Actual: 756` in `MoveOkAsync` is a lane-id delta (the journey
  short-circuited); the task text "26 vs 10" counted steps. Same bug.
- Second, independent break in the same file: task 5459 made forbidden back-steps return 422
  (`backward_transition` gate) instead of 403, so the AC7 forbidden-edge matrix needed to accept
  both (and still assert the task did not move).

# 2. How the review was verified (reusable)

- Run the same filter on clean develop and on the PR head, `--logger "console;verbosity=normal"`,
  grep `^\s+(Passed|Failed) TaskManager`, `comm` the sorted failure lists: 29 fixed, 0 new.
- Baseline develop still had 39 unrelated red tests (sprint lifecycle, terminal workflow, waiting
  lanes, execution guardrails). Say so in the verdict; do not let "suite green" be implied.
- The PR branch lagged develop by 11 commits, so the test sets differed by 3 (a merged sibling's
  new tests). Close the gap with a local `git merge origin/develop` in the review worktree (never
  pushed) and rerun the relevant groups.
- Do not print the tail of a `dotnet test` log: EF Core logging at Information makes it hundreds
  of KB. Grep the summary lines.

# 3. A merged review on board 3 ends in `feedback`, not `testing`

Observed sequence for an agent after merging (all 422/405 bodies, no `err` key):
1. `PUT status=testing` -> 422 gate `comment` (post a comment first).
2. After the comment -> 422 gate `deploy_verified` (missing: deployment).
3. `PUT status=deployment` -> "transition from 'review' to 'deployment' is not in the allowed
   transitions" (review allows only todo, busy, feedback, testing).
4. `PUT status=feedback` -> 422 gate `input_summary` (feedback is a human-input lane).
5. Post a comment that starts with `**What I need from you:** ...` (here: deploy develop), then
   `PUT feedback` succeeds.
Shortcut: post the verdict comment, then ONE comment in the "What I need from you" format, then
`PUT feedback`. `review_confidence` sent in a PUT that 422s on the status still lands (read back
to confirm). Agents must not deploy; a human deploy unblocks the move to testing.
See [[taskmanager-deploy-verified-gate-4767-implemented-lane-wiring-and-gate-order]].

# 4. Two small operational datapoints

- Comment POST double-encodes non-ASCII even with `Content-Type: application/json; charset=utf-8`
  and a UTF-8 file via `--data-binary` (a middle dot in a quoted task title came back as two
  characters). `PUT /api/v2/comment/{id}` returns 405, so it cannot be repaired. Keep comment
  text ASCII; paraphrase a title instead of quoting its special characters. Complements
  [[jengowork-api-missing-charset-mojibake-and-no-delete]], which covers the task endpoints.
- `( cmdA; cmdB ) > /dev/null &` inside a `run_in_background` Bash call makes the harness report
  "completed" as soon as the outer shell exits while the chain keeps running. Wait on a marker
  line the chain appends, with a bounded foreground loop (<10 min per call). Related:
  [[bash-run-in-background-trailing-commands-kills-child]].
