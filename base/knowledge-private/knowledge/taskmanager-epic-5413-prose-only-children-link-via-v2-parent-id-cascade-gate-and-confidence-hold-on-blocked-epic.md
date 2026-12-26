---
title: TaskManager epic 5413 (Task Detail Screen) dispatched as TODO - children were prose-only, link them with v2 parent_id; the epic parks in blocked, but a low score still raises a human-approval hold
source: JengoWork task 5413 (TaskManager board 3), TODO dispatch 2026-10-14, sprint 4 start; children 5414 / 5417 / 5418 / 5419 / 5420 / 5422; taskmanager PR #346
type: pattern
date_integrated: 2026-10-14
tags: [taskmanager, epic, parent-id, epic-progress, cascade-gate, confidence-hold, blocked, sprint, umbrella-task]
relevance_to_jengo: any epic or umbrella on board 3 that reaches todo; extends the 3629 and 5408 epic notes with the one step they did not take (linking the children)
---

# What happened

Epic 5413 was moved planned -> todo by the owner at 08:37 ("sprint 4 started") and assigned to Jengo at 09:12. Zero comments, no PR, no
worktree. Its description only lists the children (#5414, #5417, #5418, #5419, #5420, #5422), and `GET /api/v2/task/5413` returned
`children: []`, `epic_progress: null`. The epic has no code of its own, so the dispatch is coordination (see
[[jengowork-epic-todo-dispatch-drive-children-unblock-comment-before-move-gate-3629]]), not implementation.

# Core claims

1. **A prose-only epic is a dead epic.** The 5260/5263 epic machinery (children list, `epic_progress`, the "all sub-tasks finished" notice,
   the cascade gate) all key off `WorkItem.ParentId`. The 5408 session (see
   [[taskmanager-5408-board-views-epic-design-picture-sync-4-columns-not-5-strip-not-column-spec-only-held-at-70]]) rewrote children but left
   them unlinked. Fix: `PUT /api/v2/task/{child}` with `{"parent_id": <epic id>}` (0 clears). One PUT per child, returns the task with
   `parent_id` set, no status change, no `refined_spec_hash` change (only a description edit does that). Afterwards
   `GET /api/v2/task/{epic}` shows `children` (id, lane, stage, public_id) and `epic_progress` {total, terminal, percent_terminal, per_stage}.
2. **Linking arms the cascade gate on the epic.** `EpicService.CheckCascadeAsync` blocks a FORWARD move of the parent past a stage while any
   child sits at or before it (planned = position 0 lags everything). Sideways/parking moves (blocked, feedback, needs input) have no
   position and are exempt, so parking the epic in `blocked` still works while forward moves 422 with gate `epic_children`. The parent is
   never auto-moved: when the last child reaches a terminal lane, only a `[SUB-TASKS] all sub-tasks finished` comment plus a routing notice
   appear on the epic. Docs: `docs/epics-and-hierarchy.md` in the taskmanager repo.
3. **Parking choice.** `blocked` (3629 precedent) rather than `todo` (re-dispatched with nothing to do) or `feedback` (reads as a request
   for the human). Roll-up comment says how to re-arm (move back to todo).
4. **TRAP: a low `implementation_confidence` raises the advance hold even when the status is `blocked`.** Setting 20 on the epic produced the
   system comment "[CONFIDENCE] implementation_confidence 20 < threshold 80: parked for human approval in 'todo'" and
   `advance_hold_stage=execute` on the task, while `status.status` was already `blocked`. So the epic can show up in the human
   approval view although there is nothing to approve. Cost of the alternative (no score) is a gate 422 on any later move to review. I kept
   the honest 20 and added a comment saying the hold is the expected side effect, not a request to approve work. See
   [[taskmanager-advance-hold-5265-403s-agent-forward-move-review-loops-until-human-clears-watchdog-4454]].

# Sibling coordination found on the way

Children can overlap: #5417's PR #346 (<github-org>/taskmanager, open, mergeable, 756/756 vitest, 30/30 real-Chromium checks) already adds the
phase + lane badge (`.task-detail-phase-badge`) that #5418 asks for, and rewrites the same header in `TaskDetailPanel.tsx`. #5418 is
`todo` and will be dispatched on its own, so the epic session left a pointer comment on #5418 (build on #346 or wait for the merge) instead
of implementing it. Children #5414/#5419/#5420/#5422 stay `planned` (not in sprint 4): pulling them in is the owner's call, not the epic
session's. #5420's own text says "or consider standalone epic" - linked anyway because the epic description names it; one PUT with
`parent_id: 0` undoes it.

# Reuse

Epic roll-up recipe for board 3: GET epic + children (status, PRs via `gh pr list --search`), `PUT parent_id` for unlinked children,
comment on the epic (ASCII, <= 10 lines), pointer comment on overlapping todo children, score + `blocked`, re-GET status and comment list.
Use `GET /api/items/{id}/activity` to see who moved the epic and when ("sprint N started" in the detail).
