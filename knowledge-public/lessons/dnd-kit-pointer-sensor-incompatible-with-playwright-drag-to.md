---
title: dnd-kit PointerSensor is incompatible with Playwright's native drag_to()
type: tool
tags: [playwright, dnd-kit, drag-and-drop, testing]
---

# dnd-kit PointerSensor and Playwright `drag_to()`

## Core claims

1. Playwright's `locator.drag_to()` simulates the native HTML5 drag-and-drop API (`dragstart`/`dragover`/`drop`).
2. `@dnd-kit/core`'s `PointerSensor` ignores those events. It listens to raw `pointerdown`/`pointermove`/`pointerup` and requires an `activationConstraint` distance (commonly 5px) before a drag starts.
3. `drag_to()` against a dnd-kit draggable is therefore a silent no-op: Playwright reports success, no exception, but `onDragStart`/`onDragEnd` never fire.
4. Drive the pointer manually: move to the source center, `mouse.down()`, one move past the activation distance, a final move to the target with `steps=`, then `mouse.up()`.

```python
page.mouse.move(sx, sy)
page.mouse.down()
page.mouse.move(sx + 20, sy + 20, steps=5)   # cross the activation distance
page.mouse.move(ex, ey, steps=10)            # smooth path to the drop target
page.mouse.up()
```

## Takeaways

- Before writing a drag-and-drop check for a React app, grep for `@dnd-kit`, `react-beautiful-dnd`, `react-dnd`. Native `drag_to()` only works for genuine native HTML5 DnD.
- A passing script is no evidence the drag worked. Assert the state effect (the item's new lane, the new order) via the app's read API, not the absence of an exception.
