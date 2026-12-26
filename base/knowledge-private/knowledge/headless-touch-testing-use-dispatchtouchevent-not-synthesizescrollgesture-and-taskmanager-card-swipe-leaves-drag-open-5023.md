---
title: Headless touch testing - Input.synthesizeScrollGesture silently does nothing (use Input.dispatchTouchEvent, control first); TaskManager card swipes leave a dnd-kit drag open
source: JengoWork task 5023 (board 3, TaskManager) REVIEW dispatch 2026-10-07, PR <github-org>/taskmanager#286 merged, follow-up task 5063
type: pattern
date_integrated: 2026-10-07
tags: [playwright, cdp, touch, headless-verification, dnd-kit, taskmanager, review]
relevance_to_jengo: any "works on a phone" claim that was only checked with a mouse needs a real touch run, and the obvious CDP call for it gives false negatives and false taps
---

# Touch verification in headless Chromium, and the card-swipe bug it exposed

## Core claims
1. **`Input.synthesizeScrollGesture` is not a trustworthy touch probe here.** In a Playwright context with
   `has_touch=True, is_mobile=True` it scrolled a plain `position: fixed; overflow: auto` control div by exactly 0 px for
   horizontal, vertical and diagonal gestures. On the real app the same call produced a stray tap (a task modal opened) and
   scroll values that belonged to a later gesture (`scrollTop` 893 after a purely horizontal swipe). Reading "board does not
   scroll sideways on touch" off that would have been a false CHANGES REQUESTED.
2. **`Input.dispatchTouchEvent` works.** `touchStart` at the start point, 12-14 `touchMove` steps (~16 ms apart), 50 ms pause,
   `touchEnd` with empty `touchPoints`. Control div: 200 px swipe -> 185 px scroll. Always run that control first; it takes
   ten lines and separates "tool cannot do touch" from "app cannot do touch".
3. With the working probe, the 5023 board behaved: a horizontal swipe on a lane header or on a card moved `scrollLeft` to 337
   and the lanes landed with `left = 12` (the next lane snapped to the scroll-padding), a vertical swipe on a card scrolled
   `scrollTop` 335, a tap on Filter opened a dropdown that was topmost.
4. **Found while doing it (pre-existing, filed as 5063):** TaskManager puts dnd-kit `useDraggable` `listeners` on the whole
   card (`BoardView.tsx` card root) with `PointerSensor { activationConstraint: { distance: 5 } }`, and the card has
   `touch-action: manipulation`. A vertical swipe that starts on a card activates the drag at 5 px, the browser then takes the
   gesture for panning and sends `pointercancel`, and the PointerSensor never ends the drag: the board scrolls, but the 4768
   workflow action zones stay mounted (19 `[class*=board-action-zone]` elements, still there 2.5 s later) and later touches
   can hit them. Fix direction: a `TouchSensor` with a delay (or listeners on the grip only), plus ending the drag on
   `pointercancel`.

## How to apply
- Touch claim in a ticket ("usable on a phone", "swipe", "scroll on mobile") -> `dispatchTouchEvent` sequence on a control
  element first, then on the app; assert `scrollLeft/scrollTop` and the snapped lane `left`, and count leftover overlay
  elements after the gesture (a stuck drag is invisible in a screenshot taken before the next touch).
- `Input.synthesizeScrollGesture` returning without error proves nothing; never use it as the only evidence either way.
- Mouse-emulated "touch" (the implementer's 47 checks) cannot see the pointercancel path at all.

## Review notes for the same PR (what else was checked independently)
Scratch instance on a spare port with the worktree DLL + a fresh `vite build`; census of drawn scrollbars (offset - client -
borders) at 12 viewport sizes including the exact 800/801 px and 768/769 px cut-offs (model flips where the CSS says);
`elementFromPoint` for popup stacking; dark theme by clicking the sidebar theme toggle (the `localStorage` init-script
shortcut did NOT switch the theme - the App re-derives it). A real mouse drag started toward the sidebar ends the pan
(`onMouseLeave` on `.lanes`), so a failing "drag-to-pan" probe near the left edge is a probe error, not a bug.

## Connections
[[taskmanager-responsive-board-5023-sticky-always-traps-descendants-toolbar-menus-and-dialog-stacking]] (the implementer's note for
the same task), [[taskmanager-scratch-instance-dev-human-is-non-admin-seed-agent-key-and-users-via-sqlite-4966]] (scratch
bootstrap), [[headless-orchestration-no-browser-mcp-transient-playwright-install]].
