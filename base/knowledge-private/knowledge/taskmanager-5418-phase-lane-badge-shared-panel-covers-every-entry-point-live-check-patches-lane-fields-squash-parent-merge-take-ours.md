---
title: TaskManager 5418 - the phase/lane badge already rides on the one shared task panel; the real gaps were the link target and staying true; a PR built on a parent that then squash-merges conflicts textually although the content is identical
source: JengoWork task 5418 (board 3, TODO dispatch), PR #353 <github-org>/taskmanager; real Chromium run on a scratch instance (19/19)
type: pattern
date_integrated: 2026-10-14
tags: [taskmanager, task-detail, shared-component, polling, stacked-pr, squash-merge, board-3-transitions]
relevance_to_jengo: a "show X on every entry point" task is first a question of how many components render the thing; and a task that depends on an unmerged sibling PR has a cheap, mechanical way to survive that PR's squash-merge
---

# 5418: "always show phase + lane regardless of entry point"

## Core claims
1. **Count the renderers before building per-entry-point work.** Board card, All Tasks (`openTaskByPublicId`),
   deep link / notification (`openNoticeLink`), Epics/Audit/Calendar rows and Batch Review ALL end in one
   component, `TaskDetailPanel` (via `BoardView` -> `TaskEditor`, or `BatchReview`). The sibling #5417 put the badge in
   that panel's header, so the badge was already on every entry point; the sprint screen opens no task at all.
   The remaining work was quality, not coverage: the badge linked to `/board/{ref}` (the human-attention view since
   #5412, not where the task is) and went stale on a move made by someone else.
2. **"Live" in this app = polling.** There is no SignalR/SSE (checked backend: no `MapHub`); other views poll every 30s.
   The open panel now asks `GET /api/tasks/{id}` every 15s and on `visibilitychange`/`focus` (2s min gap, skipped while
   hidden). On a lane/board change it PATCHES only lane-owned fields (lane, board, transitions, executionMode, handler,
   advance-hold). The post-own-move path (`detailRefresh`) re-populates every field and clears the comment draft, so
   reusing it for a background check would eat what someone is typing (verified: half-typed title survives, 0.3s on focus).
   Do NOT call `onChanged` from the check: BoardView would drop the task from the lane list `TaskEditor` is pinned to (5374)
   and the editor would jump to another task mid-read.
3. **Stacked PR on a parent that squash-merges.** Parent #346 merged (squash) while #353 was open. Base was retargeted to
   develop up front (a squash + `--delete-branch` of the base auto-closes a stacked PR and GitHub cannot reopen it - see
   [[taskmanager-4083-mcp-task-fields-stacked-pr-autoclose-replacement-number-throwaway-api-smoke]]). The develop merge
   then CONFLICTED in every file the parent touched even though `git diff <parent tip> origin/develop` was EMPTY: the
   merge base is the old develop, so both sides "changed" the same hunks (theirs = parent, ours = parent + my edits).
   Resolution is mechanical when that diff is empty: `git checkout --ours <files>` (ours is a strict superset), then check
   `git diff --cached HEAD --stat` is empty and `git diff origin/develop -- AGENT_PROGRESS.md | grep -c '^-[^-]'` is 0.
4. **Board 3 `todo -> review` is a 403** (`transition ... not in the allowed transitions`) and the confidence monitor
   comments "auto-advance blocked" if the score lands while still in `todo`. Path that works:
   PUT confidence, PUT `busy`, POST a fresh comment, PUT `review` (the `busy -> review` 422 gate demands a comment written
   AFTER the move to busy, by the same actor). Comments written earlier do not count.

## Connections
[[taskmanager-5374-editor-lane-fixed-at-open-empty-lane-pane-pr321-and-advance-hold-blocks-busy-to-review]] (the editor stays on the lane it opened on; the same busy->review comment gate),
headless verification recipe:
[[taskmanager-review-live-verification-recipe-scratch-instance-dev-login-playwright-4773]].
Script: `scripts/verify-5418-phase-lane-badge.py` in the taskmanager repo (A-I checks; the only failing call on a scratch
instance is the vault-less `GET /api/approvals` 403).
