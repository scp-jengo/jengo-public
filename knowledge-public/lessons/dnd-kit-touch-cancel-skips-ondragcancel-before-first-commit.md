---
title: dnd-kit calls onDragStart synchronously but onDragCancel only after React commits, so a fast pointercancel strands app state
type: tool
tags: [dnd-kit, touch, pointercancel, react, library-source-reading]
---

# dnd-kit: onDragCancel is conditional, onDragStart is not

A ticket claimed "PointerSensor does not end the drag on pointercancel", leaving a UI bar mounted after a touch swipe. The installed source (`@dnd-kit/core` 6.3.1) showed the claim was wrong as stated: the pointer sensor does register a cancel handler.

The real asymmetry is in `DndContext`:

- `onStart` (after the activation distance) calls the app's `onDragStart` synchronously.
- The cancel handler builds its event only if the active sensor context exists, and that context is assigned in a layout effect after the re-render. If pointercancel arrives before that commit, dnd-kit resets its own state but never calls `onDragCancel`.
- Chrome sends pointercancel within about a frame of the activating move when it takes a touch over for panning, so on phones the window is hit reliably and app state set in `onDragStart` stays set.

## Reuse

- Never make app state a pure mirror of `onDragStart`/`onDragCancel`. Derive "is dragging" from `useDndContext().active`, or add a window-level pointercancel/pointerup safety net while the state is set.
- For touch, prefer `TouchSensor` with `{delay, tolerance}` next to `PointerSensor` for mouse.
- When a ticket names a library bug as the likely cause, grep the installed `node_modules` first; it took three greps to disprove it here.
- Verify touch behavior with CDP `Input.dispatchTouchEvent`; mouse-only drags never hit this path.
