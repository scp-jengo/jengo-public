---
title: dnd-kit 6.3.1 calls onDragStart synchronously but onDragCancel only after React has committed the drag - a fast pointercancel strands app state (TaskManager card swipe, task 5063)
source: JengoWork task 5063 (taskmanager), refinement session 2026-10-07; follows the 5023 review finding
type: tool
date_integrated: 2026-10-07
tags: [dnd-kit, touch, pointercancel, taskmanager, board, refinement, library-source-reading]
relevance_to_jengo: Any app that mirrors a drag into its own React state in onDragStart (overlays, drop-zone bars, ghosts) and clears it in onDragCancel can get stuck on touch. A ticket's "likely cause" can be wrong in a way that only reading the library source (not the ticket) shows.
---

# dnd-kit: onDragCancel is conditional, onDragStart is not

## What the ticket claimed (5063, filed from the 5023 review)
"PointerSensor does not end the drag on pointercancel", so a swipe on a card (touch-action: manipulation) leaves the workflow action zones bar mounted.

## What the installed source says (@dnd-kit/core 6.3.1, `dist/core.esm.js`)
1. The claim is wrong as stated: `PointerSensor` passes `events = {cancel: pointercancel, move, end}` and `AbstractPointerSensor.attach()` registers `events.cancel` -> `handleCancel` -> `onCancel()`. Pointercancel IS handled.
2. The real asymmetry is in `DndContext`:
   - `onStart` (activation, 5px distance) calls our `onDragStart` synchronously inside `unstable_batchedUpdates`.
   - `createHandler(DragCancel)` reads `sensorContext.current` and builds the event only `if (active && scrollAdjustedTranslate)`. `sensorContext.current` is assigned in a `useIsomorphicLayoutEffect` after the re-render. If pointercancel arrives before that commit, dnd-kit resets its own state but never calls `props.onDragCancel` (the `if (event)` guard also skips the monitor event).
3. Chrome sends pointercancel within about a frame of the activating pointermove when it takes a touch over for panning. So the window is hit reliably on phones: `zoneDrag`/`dragging` (set in our onDragStart) stay set, the zones bar stays mounted (19 zone elements, still there 2.5 s later).

Status: source-verified candidate, NOT yet reproduced with an event trace. The refined spec tells the implementer to log pointercancel + callbacks first.

## Reuse
- Never make app state a pure mirror of onDragStart/onDragCancel. Derive "is dragging" from `useDndContext().active` (read inside a child of DndContext) or add a pointercancel/pointerup safety net on window while the state is set.
- For touch, prefer `TouchSensor` with `{delay, tolerance}` (a swipe never activates, so there is nothing to cancel) next to `PointerSensor` for mouse.
- When a ticket names a library bug as "likely cause", grep the installed `node_modules` first; it took three greps to disprove it here.
- Verification must use CDP `Input.dispatchTouchEvent`, see headless-touch-testing-use-dispatchtouchevent-not-synthesizescrollgesture-and-taskmanager-card-swipe-leaves-drag-open-5023.md. Mouse-only drags (and dnd-kit-pointer-sensor-incompatible-with-playwright-drag-to.md) never hit this path.
