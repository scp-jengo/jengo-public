---
name: taskmanager-4350-sidebar-dnd-built-in-dead-sidebar-tsx-twice-33-known-failures-were-one-test-helper-bug
title: TaskManager 4350 - sidebar drag-and-drop shipped into the dead Sidebar.tsx, the "33 known AppSidebar failures" were one test-helper bug, and three merge/Windows traps
source: JengoWork task 4350 (testing-failed round 3, PR #281), 2026-10-13
type: pattern
date_integrated: 2026-10-13
tags: [taskmanager, sidebar, dnd-kit, vitest, dead-code, advance-hold, windows, diff3]
relevance_to_jengo: Four repeatable traps from one task; the first two had already cost three test rounds and weeks of "same failures as clean develop" notes.
---

# TaskManager 4350: what the third testing-failed round exposed

## 1. A feature built in the dead component, again
PR #208 (round 1) put nested folder drag-and-drop into `frontend/src/Sidebar.tsx`. That file has been dead code
since the AppSidebar redesign ([[taskmanager-sidebar-tsx-dead-code-appsidebar-live-3396]] said so on 2026-09-15) and
the unit tests passed because they rendered the dead component. the owner's screenshot showed the real symptom: in the
live `AppSidebar.tsx` the drag listeners sat on the whole top-level folder wrapper, so pressing any nested row faded
and dragged the entire "Company Software" folder.
**Rule:** before adding UI to a component, check it is actually rendered (`grep -rn "from './Sidebar'" frontend/src`,
or load the page and inspect the DOM). A green unit test on an unmounted component proves nothing.

## 2. The "33 known AppSidebar.test.tsx failures on clean develop" were ONE bug
Every session since 2026-10-04 wrote "same 33 AppSidebar failures as clean develop" and moved on. Root cause: since
task 4104 the Boards tree renders only while the sidebar's board switcher is open, and the test helper
`renderSidebar` never opened it. Five lines in the helper (click the "Boards" button) took 33 failures to 4; the last 4
were stale assertions hidden behind it (a manual AGI toggle removed in task 4160, a mock missing `boardFourEyes`, an
empty-tree test that bypassed the helper, duplicate text for a pinned board). A "known failure" count that stays
constant for weeks deserves ten minutes of reading why before it is quoted again.

## 3. dnd-kit pattern that worked (per-level sortable tree)
One `DndContext`, one `SortableContext` per tree level (id `root` / `folder-<id>`), item keys `f<id>` / `b<id>`.
Put `{...attributes} {...listeners}` and `setActivatorNodeRef` on the ROW only, never on the wrapper that also holds
nested children (that is exactly bug 1). A custom `collisionDetection` that filters droppables to the active item's own
container and kind keeps drags from landing on another level; `lockToVerticalAxis` modifier; `KeyboardSensor` with
`sortableKeyboardCoordinates`. jsdom: stub `getBoundingClientRect` per sortable in DOM order, and wait one tick after the
lift (dnd-kit adds its keydown listener in a `setTimeout`) before sending arrow keys.
Scratch-instance gotcha: a non-admin dev user only sees a folder that contains a board it can open, so seed a board in
every folder or the folder is missing from `/api/folders`.

## 4. Traps while finishing
- **Python text mode on Windows rewrites line endings.** `open(p).read()` then `open(p,'w').write()` converted a LF file
  to CRLF and turned a 150-line test diff into 1500 lines. Use `newline=''` or work on bytes, and run
  `git diff --stat` before committing.
- **diff3 conflict blocks have a fourth marker.** My resolver stripped `<<<<<<<`, `=======`, `>>>>>>>` but the
  `||||||| <base>` line survived inside the "ours" half and landed at the end of AGENT_PROGRESS.md. Grep for all four
  markers after resolving ([[agent-progress-diff3-collapses-identical-trailing-lines-695]]).
- **Advance hold, exact sequence:** `todo -> review` is 403 (transition not allowed), so go `todo -> busy` first, setting
  `implementation_confidence` in that PUT. A score under the board threshold (80) then 403s `busy -> review` ("held for
  human approval") and the server posts its own `[CONFIDENCE] ... parked for human approval` comment. Parking at
  `feedback` needs a comment of your own explaining the `busy -> feedback` move first (HTTP 422 `gate: comment`).
  See [[taskmanager-advance-hold-5265-403s-agent-forward-move-review-loops-until-human-clears-watchdog-4454]] and
  [[jengowork-todo-session-must-move-to-busy-first-review-needs-comment-after-busy-4789]]. Do not raise the score to get
  through the gate.

## Connections
[[taskmanager-radix-dropdownmenu-jsdom-testing-plus-mobile-sheet-3396]] (the same test file's jsdom quirks),
[[taskmanager-local-dev-bypass-auth-playwright-verification]] (scratch instance recipe used for the 17 real-mouse checks).
