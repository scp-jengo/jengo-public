---
title: dnd-kit PointerSensor is incompatible with Playwright's native drag_to()
source: JengoWork task 358 (taskmanager repo), 2026-08-10
type: tool
date_integrated: 2026-08-10
tags: [playwright, dnd-kit, drag-and-drop, headless-verification, testing]
relevance_to_jengo: Jengo writes throwaway Playwright verification scripts constantly (see
  headless-orchestration-no-browser-mcp-transient-playwright-install.md and the whole
  "headless-verify-*" family). Any app using @dnd-kit/core for drag-and-drop will silently
  fail this specific check unless the drag is driven manually.
---

# dnd-kit PointerSensor is incompatible with Playwright's native drag_to()

## Core Claims

1. Playwright's `locator.drag_to()` simulates the native HTML5 Drag-and-Drop API
   (`dragstart`/`dragover`/`drop` events).
2. `@dnd-kit/core`'s `PointerSensor` does not listen for those events at all — it listens
   for raw `pointerdown`/`pointermove`/`pointerup`, plus an `activationConstraint` distance
   threshold (commonly 5px) before it recognizes a drag has started.
3. Calling `drag_to()` against a dnd-kit draggable is a silent no-op from dnd-kit's
   perspective: Playwright reports success, no exception is thrown, but the app's
   `onDragStart`/`onDragEnd` handlers never fire and no state changes.
4. The fix is to drive the pointer manually: `mouse.move()` to the source element's center,
   `mouse.down()`, at least one `mouse.move()` past the activation-distance threshold, a
   final `mouse.move()` to the target's center (with `steps=` for a smooth path), then
   `mouse.up()`.

## Key Concepts

- **PointerSensor** — dnd-kit's default input abstraction; deliberately bypasses the native
  HTML5 DnD API because that API has known accessibility and cross-browser inconsistency
  problems dnd-kit was built to avoid.
- **activationConstraint** — a dnd-kit sensor option (e.g. `{ distance: 5 }`) that requires
  the pointer to move a minimum distance before a press-and-hold is classified as a drag
  rather than a click. A `mouse.down()` immediately followed by `mouse.up()` at the same
  coordinates, or a `move()` straight to the target without an intermediate step, can fail
  to cross this threshold and also silently no-op.

## Architecture / Mechanism

```python
card_box = card.bounding_box()
target_box = target_lane.bounding_box()
start_x, start_y = card_box["x"] + card_box["width"] / 2, card_box["y"] + card_box["height"] / 2
end_x, end_y = target_box["x"] + target_box["width"] / 2, target_box["y"] + target_box["height"] / 2
page.mouse.move(start_x, start_y)
page.mouse.down()
page.mouse.move(start_x + 20, start_y + 20, steps=5)   # cross the activation distance
page.mouse.move(end_x, end_y, steps=10)                # smooth path to the drop target
page.mouse.up()
```

## Implications for Jengo

- Before writing a Playwright drag-and-drop check against ANY React app, grep the frontend's
  `package.json`/imports for `@dnd-kit`, `react-beautiful-dnd`, `react-dnd`, or similar —
  each has its own input model, and native `drag_to()` only works for real native-HTML5-DnD
  implementations (`draggable="true"` + native events), which is now the minority case in
  modern component libraries.
- A verification script that "passes" here (`drag_to()` throws nothing) is not evidence the
  drag worked — always assert the actual server-side/state-side effect (a moved item's new
  swimlaneId, a reordered list) rather than trusting the absence of an exception from the
  drag call itself. This is the same "absence-of-error ≠ success" trap the existing
  headless-verify-* family already warns about, just at the input-simulation layer instead
  of the network layer.

## Connections to Existing Knowledge

- [[headless-orchestration-no-browser-mcp-transient-playwright-install]] — the broader
  pattern of standing up a transient local Playwright browser for headless verification;
  this doc is a narrower gotcha inside that same workflow.
- [[taskmanager-fullscreen-edit-48-refined]] / task 48's Playwright pattern — this repo's
  established "own port, own sqlite db, dev-bypass auth, throwaway board seeded via API"
  verification harness, which task 358 reused and extended with this drag-and-drop check.

## Actionable Takeaways

- Default to manual pointer-event simulation for any drag-and-drop check against a
  dnd-kit-based UI; only reach for `drag_to()` after confirming the target library uses the
  native HTML5 DnD API.
- Always pair the input-simulation with a state-based assertion (re-fetch the moved
  item/record via the app's own read API) rather than trusting that the simulated gesture
  "must have worked" because no exception surfaced.
