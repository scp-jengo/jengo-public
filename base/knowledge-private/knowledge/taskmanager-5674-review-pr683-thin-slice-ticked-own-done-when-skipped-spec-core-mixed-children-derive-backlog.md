---
title: Task 5674 review - PR #683 ticked its own "Done when" list but skipped the spec's core (epic cascade); probing mixed sub-task states found a derivation bug
source: JengoWork task 5674 (board 3), review dispatch execute ready -> review backlog, 2026-10-21; <github-org>/taskmanager PR #683 (execute run) and PR #557 (earlier doc-only draft)
type: discovery
date_integrated: 2026-10-21
tags: [taskmanager, board3, review-lane, epics, human-board, probe-tests, baseline-compare]
relevance_to_jengo: a PR body can carry its own, narrower "Done when criteria" than the task text; ticking them proves nothing. Review against the task spec and the sibling design doc, and probe the states the PR's own tests skip.
---

# What happened

The TODO-template prompt arrived for the REVIEW lane (transition `execute ready -> review backlog`, task already at `review backlog`). Same as the 5972 precedent: read the live status first, then review instead of implementing.

Two PRs were linked: #557 (my own earlier draft: design doc only, `docs/board-types-and-epic-lifecycle.md`) and #683 (opened by the execute run under the owner account, +170/-8, 10 files, no JengoWork comment from that run).

PR #683 delivered: `BoardTypes.Human`, a "Human Tasks" template (backlog/doing/done/archive), `EpicService.DerivedStatusAsync` exposed as a read-only `derivedEpicStatus` on `GET /api/tasks/{id}`, i18n + `BOARD_TYPES`. Its body listed four "Done when criteria", all ticked - but those were rewritten by the PR author, not the task's. The task text names three things the PR lacks: the done-cascade (epic to done moves sub-tasks acceptance -> done), the five epic statuses actually living on the epics board (the template still has draft / epic backlog / refining / in progress / done / archive), and sprint detection that holds for finished/obsolete siblings.

# How the review found real defects, not only gaps

1. Throwaway probe tests in a detached review worktree (merge of PR head + current develop, `git merge --no-commit`): added `[Fact]` cases to `EpicApiTests.cs` with the epic on an epics board and the children on a CODE board (the PR's own tests put children on the epics board, which is not how epics are used). Result: all-acceptance, all-obsolete, all-done were right; `done + acceptance` and `obsolete + acceptance` returned `backlog`. Cause: the "all in acceptance" test requires every child to be exactly in `acceptance`. Revert with `git checkout -- <file>`, never commit.
2. Baseline compare of a red wider run: 10 failures on the PR+develop merge; the same 10 on a pristine `origin/develop` worktree (`BoardModeApiTests.KanbanBoard_plannedToTodo...`, `EpicsApiTests.Dependencies_are...`, `TerminalWorkflowApiTests.AcceptanceRejection_otherBackSteps...` x7, `Terminal_leavingIsAllowed...`). Pre-existing, so they say nothing about the PR; state both runs in the review.
3. `grep` the new i18n key for a consumer: `typeHuman` was added in en/nl but nothing used it, and the new-board `<select>` in `App.tsx` had no `human` option.

# Verdict and routing

Changes requested. GitHub review as a PR comment (own-account rule: the PR author is owner, our token is <ci-account>, so no formal approve/request-changes), one ClickUp-side comment with TL;DR, then ONE `update_task {review_confidence:88, status:"execute backlog"}` (200, no err) - the failed-review move documented in the 5972/6151 notes. Both throwaway worktrees removed afterwards.

# Reuse

- On a review dispatch, diff the PR against the TASK text (and any design doc on a sibling branch), not against the PR's checklist.
- Always run the states the PR's tests skip; for a derived value, build the mixed cases (finished + in-flight siblings).
- Two open PRs on one task: tell the next run which branch continues and which closes; do not close the doc-only one while it is the only copy of the design.
- Related: knowledge `taskmanager-5972-board3-review-lane-agent-moves-review-ready-lands-testing-backlog-todo-template-reaches-review-dispatch.md`, `jengo-live-meeting-6151-pr119-merged-branch-truncated-files-took-theirs-claim-false-board3-review-failed.md`.
