---
title: 5713 review (Jengo strip home drill-down): PR merged before review, AUTO-ADVANCE comment claimed 'deployment' but status stayed review, unbuilt sub-task requirement checked against live data
source: Task 5713 review (2026-10-19, <github-org>/taskmanager PR #535 merged as 6f83656)
type: pattern
date_integrated: 2026-10-19
tags: [taskmanager, review, human-view, jengo-strip, auto-advance, deploy-verified-gate, feedback, live-data-check]
relevance_to_jengo: anyone reviewing a TaskManager task whose PR the implementing session already merged, or weighing an unbuilt human requirement
---

# 1. Shape of the dispatch

- The implementing session merged its own PR (#535, 08:02:52Z) and moved the task busy -> review 44 s later.
  The review dispatch therefore sees a MERGED PR and a task still in `review`: review the merged diff against the
  acceptance criteria, do not look for an open PR.
- An `[AUTO-ADVANCE]` comment said the task was "advanced to 'deployment'" because review_confidence 85 >= 80, but the
  live status stayed `review`. The lane table (review allows only todo, busy, feedback, testing) denies
  review -> deployment (403), so the claimed advance never actuated. Trust `GET .status.status`, not that comment.
- The review_confidence of 85 was already on the task from the implementing session (no reason text). Overwrite it with
  your own number; a review PUT that sets review_confidence together with `status=testing` returns a DIFFERENT 422
  (`completion_evidence` / `evidence_unverifiable`) than a bare `status=testing` (`deploy_verified`, missing deployment).
  The score still lands even when the status 422s.
- End state on board 3 is unchanged from [[taskmanager-5819-phase3-e2e-red-was-stagelane-vocabulary-reuse-plus-board3-merged-review-ends-in-feedback-deploy-wait]]:
  `**What I need from you:**` comment first, then `PUT feedback`.

# 2. What the review found

- Per-board strip (collapsed by default, header + count, expand -> phases -> tasks) was already live (version 723 contains
  cc0fa66). PR #535 only adds the HOME-scope drill-down: JengoTaskDto gained board name/public id and
  `BlockedOnBoardPublicId`, HOME remembers its expansion under the `@home` localStorage key. Lane.Board is Included in
  LoadRowsAsync, so the new fields are never empty at runtime.
- Evidence: HumanView API tests 55/55, `tsc -b` clean, vitest HumanAttentionView 80/81. The one red test (5535 Intervene
  link gets `?jengo_task=` appended) fails identically on develop before the PR (checked by checking out the parent commit
  in the same worktree, node_modules reused). Pre-existing, not the PR's.
- Disk was 99% full (4.5 GB free): `npm ci` took ~4 min and fit; remove the review worktree afterwards.

# 3. Unbuilt human requirement: measure it on live data before calling it a blocker

the owner's comment asked that sub-tasks tested against their parent stay out of the human view. The PR did not build it and
did not say so. Instead of guessing a filter, count the live effect: GET /api/human-view (home scope) lists the cards;
GET /api/v2/task/{id} exposes `parent_id`. Result: 412 cards, 2 sub-tasks (both input questions a human must answer),
0 in acceptance/approval. So the filter is a design question (which columns?), not a defect: approve, flag it in the
verdict comment and in the human ask, state the default.
