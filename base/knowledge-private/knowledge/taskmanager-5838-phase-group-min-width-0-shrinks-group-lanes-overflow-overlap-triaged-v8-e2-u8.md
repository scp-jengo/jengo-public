---
title: TaskManager 5838 - overlapping swimlanes on the full board are a CSS flex-shrink bug in .phase-group (min-width: 0), reproducible with a static HTML page and the real App.css; triaged V8 / E2 / U8 / IC85
source: JengoWork task 5838 (board 3, TaskManager), session agent-5a2937, 2026-10-18
type: discovery
date_integrated: 2026-10-18
tags: [taskmanager, jengowork, full-board, phase-groups, css, flexbox, min-width-0, flex-shrink, playwright, static-repro, prioritization-lane, dispatch-label]
relevance_to_jengo: whoever implements 5838 (one CSS rule + a layout guard); anyone who has to prove a TaskManager layout bug without running the backend; anyone dispatched as TODO on a task in `prioritization backlog`
---

# 5838 - "swimlanes from the different phases overlap in the full board view"

## What happened
- Task created 19:18:24 by the owner (title only, empty description), `draft` -> `ready` 19:18:26, assigned to Jengo 19:18:27, TODO-labelled dispatch right after. Live status was `prioritization backlog`; the prompt's "Description" was the lane text (score-first triage). Same dispatch-label trap as 5534 / 5811: score, do not implement. No worktree, no PR.
- Wrote value 8, effort 2, urgency 8, intent_confidence 85 in one PUT. 85 >= threshold 80, so the server wrote `[CONFIDENCE] ... auto-advanced to 'prioritized'` and the lane pipeline carried the task on to `schedule backlog` in the same second (no hold, no 403). Rationale comment posted after reading the echo, as the 5811 note says.

## Root cause (verified, not guessed)
- `frontend/src/App.css` (end of file, task 5736 block): `.phase-group { display:flex; flex-direction:column; min-width:0; min-height:0 }`. It is a direct flex item of `.lanes` (`display:flex; overflow-x:auto`), so it has the default `flex-shrink: 1` and, because of `min-width: 0`, no content floor.
- `.lane` is `width: 292px; flex-shrink: 0`. When the whole strip is wider than the viewport the groups shrink to fit, their lanes do not, and the lanes overflow the group box and paint over the next group.
- Measured in headless Chromium at 1600px with 5 groups / 11 lanes: group widths 134 / 412 / 412 / 273 / 273 px, lane overflow 158-485 px, 9 overlapping lane pairs; 900 and 1280 px the same. In the compact scroll model (`max-width: 768px` or `max-height: 800px`, `.board-canvas > .lanes { width: max-content }`) nothing overlaps, which is why it shows only on a roomy desktop window.
- Fix tried in the same page: `.phase-group { flex: 0 0 auto; min-width: auto }` -> 0 overlaps at every width, lane height (754px) and per-lane card scroll unchanged, `.lanes` scrollWidth 3370 so the board scrolls sideways. The collapsed rail (`.phase-group-collapsed`, fixed 52px) is unaffected.

## How to repro without the backend (reusable)
1. `git show origin/develop:frontend/src/App.css > App.css` into a stamped scratch dir.
2. Static HTML that mirrors BoardView: `.board.board-canvas > .lanes > section.phase-group > button.phase-group-head + .phase-group-lanes > div[data-lane-id] > .lane`. Each lane in BoardView is wrapped in a classless `motion.div`; include it.
3. Python Playwright (`chromium.launch()`, no server), measure `getBoundingClientRect` of each `.lane`, count pairs where `left < previous.right`, then `add_style_tag` the candidate fix and measure again. jsdom (the repo's vitest setup) has no layout, so it cannot see this class of bug.

## Notes for the implementer
- The regression guard cannot be a jsdom DOM test. Options: a CSS contract test on `.phase-group` (no `min-width: 0`, `flex-shrink: 0`) or a Playwright layout check. Existing phase tests: `BoardView.phaseCollapse.test.tsx`, `boardPhaseGroups.test.ts` (DOM and grouping only).
- Introduced by 5736 (collapsible phase groups, merged 2026-10-18 as PR #516) on top of 5667 (server-side canonical phase order). Not verified on the live board with real data.

## Links
- taskmanager-5534-todo-dispatch-at-prioritization-backlog-task-raced-to-refined-refinement-assumed-vue-stack.md
- taskmanager-5811-wf8-score-first-triage-honest-intent-70-parks-at-80-hold-status-put-403-correct-the-announced-move.md
- taskmanager-5819-phase3-e2e-red-was-stagelane-vocabulary-reuse-plus-board3-merged-review-ends-in-feedback-deploy-wait.md
