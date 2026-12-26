---
title: TaskManager 5534 - a TODO-labelled dispatch at the first hop (prioritization backlog) was overtaken by the lane pipeline in 3 minutes, and the auto-refinement comment described a Vue/router stack the repo does not have
source: JengoWork task 5534 (board 3, TaskManager), session agent-b4bd92, 2026-10-14
type: discovery
date_integrated: 2026-10-14
tags: [taskmanager, jengowork, prioritization-lane, dispatch-label, live-status, refinement-quality, slide-over, human-attention, task-detail-panel]
relevance_to_jengo: whoever schedules or implements 5534 needs the real hosting plan; whoever gets a TODO label on a task in an early lane needs the "re-read the activity trail before acting" step
---

# 5534 - slide-over task detail from the Needs Human Attention screen

## What happened
- Task created 08:18 in `draft`. At 10:04:40 it moved `draft` -> `prioritization backlog` with scores already attached (value 8, effort 3, intent 92, implementation 78 in the same edit; urgency 55 was already there). A TODO-labelled session (me) was dispatched 6 s later.
- While I was reading the code the task moved on its own: `prioritized` 10:06:41, `next` 10:06:46, a refinement comment + `refined` at 10:07:27. Every row shows "the owner" (the shared API key), so the activity trail cannot tell human from agent.
- Same dispatch-label trap as 5395, 5466, 5388, 5383 (live status beats the "TODO" label), with a new twist: the live status can change DURING the session. Re-read `GET /api/items/{id}/activity` (UTC timestamps, `fromLane -> toLane`) before the first write, not only at the start.

## The refinement comment was written for the wrong stack
It proposed `TaskSlideOver.vue`, `router.push('/task/{id}')`, a `/task/{id}` full page and a `w-[480px]` drawer. TaskManager's frontend is React with no vue-router; URLs are `route.ts` + `history.pushState`. "No backend changes, effort 3 confirmed" came with it. Cheap check that exposes this: `git ls-tree origin/develop frontend/src | grep -c '\.vue$'` -> 0.

## The real hosting map (origin/develop, 2026-10-14)
1. Today a card click calls `openTaskByPublicId` (App.tsx) -> `setView('board')` + `initialTaskRef` -> BoardView loads the whole board and opens `TaskEditor` (a fullscreen overlay). The attention view unmounts, so scroll, chip filter, expanded columns and "show more" are lost.
2. `HumanAttentionView` calls `onOpenTask` in six places: card title, Answer, Decide, Open, Jengo-strip task title, strip "blocked on" link.
3. `TaskDetailPanel` is already hosted outside BoardView by `BatchReview.tsx` (onChangeLane = `api.transition`, onChangeBoard = `api.moveItemToBoard`, dirty guard through `onDirtyChange`). A slide-over inside `HumanAttentionView` follows that pattern; cards carry their own board ref so the home scope works too.
4. Open PRs editing `TaskDetailPanel`: #346 (compact sticky header, 5417), #347, #344, #249, #173, #166. No open PR touches `HumanAttentionView`.
5. Scores: effort 5 is more honest than 3 (host component, 6 call sites, leave-guard, queue reload, narrow-column layout, en+nl, Playwright). Urgency 55 is outside the documented open scale of roughly 1-20 (`AutoFillEstimator` prompt) and inflates Value x Urgency / Effort^2.

## What I did
No code, no worktree, no status change (task is `refined`, my dispatch was for an earlier lane). One comment on the task with the corrected plan and the score remarks; scores left untouched because later lanes already consumed them.

## Reusable
1. A TODO label on a task sitting in `prioritization backlog` means: score or stand down, never implement. If the task has already moved, stand down and add only the information the next stage needs.
2. An auto-refinement that names files or frameworks must be checked against `git ls-tree` before anyone builds on it.
3. `gh` for `<github-org>/*`: `GH_TOKEN` from `git credential fill` worked again (keyring token not needed).

## Links
- taskmanager-5395-remove-task-chat-panel-triaged-v3-e5-u2-controller-also-hosts-dispatch-5023-already-mitigates-small-screens.md
- taskmanager-5466-prioritized-entry-fence-draft-someday-bypass-premise-true-draft-has-no-step-pr327-conflicting.md
- taskmanager-confidence-hold-fires-late-write-time-covers-only-prioritize-refine-lanes-sweep-starts-at-todo-5531.md
