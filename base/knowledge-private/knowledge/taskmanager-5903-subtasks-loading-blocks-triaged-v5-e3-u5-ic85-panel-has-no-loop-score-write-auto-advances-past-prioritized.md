---
title: TaskManager 5903 - "endless subtask loading blocks" triaged V5/E3/U5/IC85; SubtasksPanel has no loop to fix, and an intent_confidence >= 80 score write auto-advances the task past `prioritized` within seconds
source: JengoWork task 5903 (board 3, TaskManager), session agent-5719c4, 2026-10-19
type: discovery
date_integrated: 2026-10-19
tags: [taskmanager, jengowork, prioritization-lane, score-first-triage, confidence-automation, subtasks-panel, task-detail, rate-limit-429, meeting-derived-task]
relevance_to_jengo: whoever refines or implements 5903 (start with a live browser repro, not a code edit); any TODO-labelled session dispatched at `prioritization backlog`
---

# 5903 - subtasks section shows endless "loading" blocks when a task has no subtasks

## What happened
- Created from live meeting IERLFV (the owner, 2026-10-19 09:53) at `prioritization backlog`; a TODO-labelled session was dispatched. Same dispatch-label trap as 5534 / 5811: the live status decides, so this was a score-first pass, no worktree, no PR.
- Scored V5 / E3 / U5 / intent 85 in ONE PUT (`{"value":5,"effort":3,"urgency":5,"intent_confidence":85}`). The PUT echo already read `schedule backlog`: the confidence automation wrote `[CONFIDENCE] intent_confidence 85 >= threshold 80: auto-advanced to 'prioritized'` and the lane pipeline carried the task on to `schedule backlog`. No explicit `prioritized` status PUT was needed (or sent). So: write scores, read the echo, and only then word the rationale comment ("the lane moved it on", not "moving to prioritized").
- The shared API key returned HTTP 429 twice in a row (a read and the first score PUT). The 429 PUT wrote nothing (re-GET showed all scores null). Back off 15-20 s and retry; check for an `err`/empty body before trusting any response.

## Why the description's suspected cause is probably wrong
- `frontend/src/SubtasksPanel.tsx` (identical on develop 4bd707b and main 50c6c73): one `api.hierarchy(itemId)` call in a cancel-guarded effect; while `view` is null it renders ONE `<p>Loading...</p>`; with `children.length === 0` it renders `subtasks.none`. No paging, no IntersectionObserver, no "load more" anywhere in the panel; `TreeNode` only recurses over existing children.
- `GET /api/items/5903/hierarchy` answers in ~0.2 s with `children: []`; `/dependencies` returns `{"dependsOn":[],"blocks":[]}`. So the server side is not the loop.
- The only IntersectionObserver in TaskDetailPanel is the comments-tab one (~line 620). The suspect space is therefore the HOST (TaskDetailPanel / TaskEditor remounting or `detailRefresh` churn, `SubtasksPanel key={detail.task.id}` at ~line 2108) or a different section. The transcript names "subtask, parent task, epic, blocked by, subtask loading" in one breath, so which section multiplies is genuinely open.
- Same meeting also asked for: one scrollbar for the whole detail, page jumping to the top when opening comments, header re-layout, effort next to priority score, workflow buttons above the description, a sprint-ended task returning to planning, one chat button instead of two, two-way relation labels (parent/child, blocks/blocked by). Those are separate asks; do not fold them into this bug.

## Reusable
1. When a bug description gives a "probable cause" that names a missing stop-condition, grep the named component first: here the premise did not survive a five-minute read, which moved effort from "one-line guard" to "needs a live repro".
2. First refinement step for 5903: open the detail of a childless task in a real browser (Playwright is installed), scroll, and count repeated nodes / network calls; check whether the multiplication tracks `detailRefresh` or the comments scroller.
3. Meeting screenshots (`screenshots/IERLFV/2026-10-19T07-53-*.jpg`) would settle it, but a recursive `find` over C:/projects timed out (120 s) on this host; look under the jengo-agi meeting store instead of walking the tree.

## Links
- taskmanager-5811-wf8-score-first-triage-honest-intent-70-parks-at-80-hold-status-put-403-correct-the-announced-move.md
- taskmanager-5534-todo-dispatch-at-prioritization-backlog-task-raced-to-refined-refinement-assumed-vue-stack.md
- taskmanager-confidence-hold-fires-late-write-time-covers-only-prioritize-refine-lanes-sweep-starts-at-todo-5531.md
