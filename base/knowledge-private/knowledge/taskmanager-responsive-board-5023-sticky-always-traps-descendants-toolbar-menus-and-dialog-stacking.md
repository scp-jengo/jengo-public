---
title: TaskManager small-screen board (task 5023) - a sticky header traps its popups; scroll census, thumb-drag and control-viewport recipe
source: JengoWork task 5023 (board 3, TaskManager), TODO dispatch 2026-10-07, PR <github-org>/taskmanager#286
type: pattern
date_integrated: 2026-10-07
tags: [taskmanager, css, sticky, z-index, stacking-context, playwright, scrollbars, jsdom, abandoned-wip]
relevance_to_jengo: any layout change that makes a header/toolbar `position: sticky` (or fixed) silently re-levels every popup inside it; the verification recipe proves scroll-model claims with numbers instead of screenshots
---

# 5023: one scroll model for the board on small screens, and the stacking trap it exposed

## Outcome
PR #286 (develop). Below 768px wide or 800px tall the lane board is ONE scroller (`.board.board-canvas`); taller and wider
screens keep the task 3505 model (see [[taskmanager-lane-scroll-3505-isolated-devbootstrap-seed-plus-dual-css-block]]).
14px grabbable bars (recipe from [[playwright-headless-hide-scrollbars-zeroes-gutter-and-taskmanager-sidebar-drag-resize-shipped-3783]]).
The CSS block is LAST in `App.css` on purpose: the old phone rules sit before the "ClickUp-style" and "Paca shell" layers, so
`.lane { width: 84vw }` had been losing to `.lane { width: 292px }` for months.

## Core claims
1. **`position: sticky` ALWAYS creates a stacking context, even with `z-index: auto`.** The compact layout pinned the board
   sub-header and toolbar to the left edge (so title and toolbar stay put while lanes scroll sideways). Everything inside is
   then capped at the container's own level:
   - the toolbar (z 6) held `.toolbar-dropdown` (z 30), but BoardView renders its click-away layer as a sibling
     (`position: fixed; inset: 0; z-index: 20`). The menus drew fine and swallowed every click - the layer was on top.
     Fix: raise the STICKY CONTAINER above the layer (25); raising the dropdown's own z does nothing.
   - `ResponsibilityStrip` renders `.modal-backdrop` (fixed, z 50) inside the sticky sub-header, so the dialog slid under the
     toolbar and the app top bar. Fix: `createPortal(..., document.body)`.
2. **Prove stacking with `document.elementFromPoint`, not with `is_visible()`.** Probe a point inside the popup and a point on the
   chrome it should cover, then check `overlay.contains(top)`. Playwright's click error "`<div></div> intercepts pointer events`"
   names the culprit directly. A roomy-viewport control (same code, no sticky) that passes makes the diagnosis airtight.
3. **Scroll census must count only scrollers that draw a bar.** Elements with `overflow: auto` + overflow include deliberately bar-less
   chip strips (`.board-view-tabs` has `scrollbar-width: none`). Filter on `offsetWidth - clientWidth - borders > 0` (vertical) and
   `offsetHeight - clientHeight - borders > 0` (horizontal), and launch Chromium with `ignore_default_args=['--hide-scrollbars']`
   or every gutter reads 0.
4. **A real mouse drag of a native scrollbar thumb works in headless Chromium once scrollbars are on:** `mouse.move(canvas.left+20,
   canvas.top+clientHeight+7)`, `down`, `move(+150)`, `up` -> `scrollLeft` moved 351px. That is the honest test for "I want to be
   able to drag this bar" (the owner, meeting 2026-10-07); a 14px gutter alone is only a claim.
5. **jsdom:** `pageX` is derived from `clientX`; `fireEvent.mouseDown(el, { pageX })` is ignored, pass `clientX/clientY`. Element
   `scrollLeft/scrollTop` are plain settable properties, so a pan handler that writes them is assertable.
6. **vitest under load:** one full run on the shared host failed 3 unrelated tests (BoardView.dropZones, WorklogView) that passed 3x
   in isolation and in the next two full runs. Re-run suspects alone before blaming the diff.

## Adopting an abandoned WIP (what made it fast)
The dead session left `C:\temp\<taskId>\` (check scripts, `scratch.db`, token, `board.json`, screenshots) and an ORPHAN scratch
server still listening on its port from the worktree's own DLL. Reusing both saved the whole bootstrap. Its own check script had a
wrong card-grip selector, so it reported "dragging a card between lanes fails" - exactly where it died, debugging a non-bug. A
control experiment (same gesture at roomy and compact viewport, log the network calls) showed the drag was fine in 2 minutes.
Kill the orphan by the PID that owns the port (`Get-NetTCPConnection -LocalPort`), never by image name.
See [[worktree-pending-diff-prior-session]] and [[live-concurrent-worktree-detection-via-repeated-diff-growth]] for the
"is it really dead" test (here: last write 70 min old, three identical `git status` reads, process CPU flat).

## Implications
- Before making any container sticky, grep it for descendants with `position: fixed/absolute` + z-index and for siblings that
  render click-away layers; decide per popup: portal it, or lift the container.
- For layout tickets, acceptance numbers beat screenshots: census of drawn scrollbars per viewport, gutter px, pinned-edge deltas,
  `scrollLeft` after a real thumb drag.
- Not touched, worth knowing: the task detail screen (card click) has its own nested scrollers; on phone width the app top bar
  (z 70) sits above z-50 dialogs - both pre-existing.

## Update 2026-10-13 - round 2 (PR #323, task editor + drag-zone bar) and why the task came back
- The round-1 comment honestly scored implementation_confidence 78 and listed four unconfirmed items; the cross-stage monitor
  (5275) read 78 < 80 as a failure and moved the task testing -> todo, although PR #286 was merged and nobody had failed it. The
  automated "AI Test Score 34" comment (no merged_in_sha) is not a human verdict either (same family as
  [[taskmanager-confidence-monitor-bounces-human-gated-task-testing-to-todo-5121]]). Round 2 closed the agent-doable item
  (task editor + drag bar) and the score went to 82 honestly; the remaining ones (real touch device, the 800px cut-off, tall screens
  keeping per-lane scrolling) stay as named uncertainties, not hidden.
- Where to look if "still unusable on a small screen" comes back: board = `.board.board-canvas` (PR #286, <768px wide or <800px tall);
  task editor = `.task-editor-detail` is the only vertical scroller under 1100px wide or 800px tall, lane list hides under 1100px,
  chat starts collapsed under 1400px (a stored choice always wins) and floats over the detail under 1100px; drag-zone bar is a grid of
  tiles on compact screens (237px on a phone instead of 705px, which was also clipped off the top).
- The dead session had marked PR #323 ready (22:11Z) but never posted the completion comment or moved the status, so the task sat
  busy and was dispatched again. Cheap order for that dispatch: merge develop (only AGENT_PROGRESS.md conflicts, keep both sides, develop's
  entries first), re-run tsc + full vitest, confirm any "same failures as clean develop" claim yourself by running just that one test
  file on a detached `origin/develop` worktree with `node_modules` junctioned (`cmd //c "mklink /J node_modules <other worktree>\frontend\node_modules"`,
  `rmdir` the junction BEFORE `git worktree remove`), then rebuild the branch as a scratch instance and rerun the prior session's
  verify script from `C:\temp\<taskId>b\` (it still had 60 checks ready; only the port, the seeded task public id and paths changed).
- Dark-theme check for TaskManager in one line: `document.documentElement.setAttribute('data-theme','dark')` (the CSS keys on
  `[data-theme="dark"]`), then screenshot; no theme toggle click needed.
- Seeding a scratch board with `POST /api/items` only works for lanes without a score gate (the first few lanes); the 422
  `{"gate":"scores"}` on the rest is expected and does not stop the board/editor probes.
