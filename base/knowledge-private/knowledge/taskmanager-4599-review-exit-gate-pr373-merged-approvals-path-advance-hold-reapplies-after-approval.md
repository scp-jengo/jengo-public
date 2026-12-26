---
title: 4599 review-exit gate PR #373 merged; approvals path ungated; advance hold re-applies after a human approval and review -> needs input is not an allowed transition
source: JengoWork task 4599 REVIEW dispatch, 2026-10-14
type: pattern
date_integrated: 2026-10-14
tags: [taskmanager, review, merged-in-version, advance-hold, 5265, 5522]
---

# Facts
- PR #373 (the owner's session, base develop, 7 files) implements the review-exit gate `merged_version_required` in DeployVerificationService.CheckReviewExitMergedVersionAsync. Wired into Move, MoveToBoard, v2 PUT, TasksController and the confidence auto-advance. Build clean, 2109/2109 tests. Squash-merged d67d724.
- Gap: WorkflowApprovalsController (approval-gated review moves) does not call it. PR #367 has its own fuller CheckReviewExitAsync (incl. approvals and open-PR discovery by title/branch) and now duplicates #373: it must drop its copy when updated from develop and keep the approvals check.
- PR-existence probe is a GitHub text search on the task number (`is:pr <id>`; `in:title,body,head` is accepted by the API, `head` is ignored): short ids can match unrelated PRs and hold a no-code task.
- Agent cannot clear an advance hold even after a human approved it: a later [CONFIDENCE] comment re-applied advance_hold_stage=refine while intent_confidence stayed 70. PUT testing -> 403 (task 5265). review -> needs input is NOT an allowed transition on board 3; `feedback` is accepted and is the agent-reachable resting status.
