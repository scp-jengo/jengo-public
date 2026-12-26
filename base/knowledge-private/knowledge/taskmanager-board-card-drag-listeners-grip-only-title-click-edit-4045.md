---
title: TaskManager board cards drag only from a tiny hover-only grip; the click-to-edit title button (2585eb9) took over the one big surface
source: JengoWork task 4045 (limit title editing to a small icon, rest of card drags), refined 2026-09-24
type: pattern
date_integrated: 2026-09-24
tags: [taskmanager, board, dnd-kit, drag-and-drop, card, ui-regression, refinement]
relevance_to_jengo: taskmanager IS JengoWork, the primary task tracker. Anyone touching the board Card component (drag, title edit, quick actions) needs this wiring map to avoid re-breaking drag or touch scrolling.
---

# Board card drag wiring (frontend/src/BoardView.tsx, `Card`)

## What the code actually does (origin/develop @ 9a3046e, 2026-09-24)

1. `useDraggable({ id: item.id })` in `Card`; `listeners` + `attributes` are spread ONLY on the
   `.card-drag-grip` span (13px GripVertical icon, `opacity:0` until `.card:hover`).
   The card root gets only `ref={setNodeRef}` and the transform style. So the grip is the sole drag handle.
2. Commit `2585eb9` "feat: make task cards more interactive" (2026-09-17) turned the title into a
   `<button class="card-title card-title-button">` that starts inline editing on click. It fills most of
   the card, so the natural drag target became a non-drag target. User report: "now its hard to drag/drop".
3. Sensors: `PointerSensor` with `activationConstraint: { distance: 5 }` (BoardView ~L197). Click vs drag
   is already disambiguated, and dnd-kit installs a one-shot capture-phase click swallower after a drag
   activates, so moving `listeners` to the card root should not open the task on drop.
4. Interactive children already `stopPropagation` on `onPointerDown` (pickers, popovers, quick buttons,
   title input), so they will not start a drag once `listeners` sit on the root. The checkbox label only
   stops `click` (a bare click is fine; press+move would drag, which is acceptable).
5. `.card` has `touch-action: manipulation` while the grip has `touch-action: none`. Whole-card drag on
   touch would fight column scrolling, so the grip should stay the touch handle.
6. Do NOT spread dnd-kit `attributes` on the card root: it adds `role="button"` to a container holding
   real buttons/inputs. Keep `attributes` on the grip.
7. `board-view` locale keys sit in `frontend/src/i18n/locales/{en,nl}.ts` (`boardView.dragTaskTitle`
   ~L602); several Card strings ("Click to edit title", "Copy task link", "Open task") are hard-coded English.
8. No frontend test covers Card or board drag (no BoardView test file, no e2e dir); drag verification needs a
   real Playwright pointer drag or a manual pass.

## Reuse
- Any "make X the drag area" change on this board: move `listeners`, keep `attributes` on the grip, leave the
  grip's `touch-action: none`, and re-verify the four interactive clusters (checkbox, pickers, quick actions,
  title input) do not start a drag.
- Local checkout `C:\projects\taskmanager` is on `main`; read `git show origin/develop:<path>` (see
  `taskmanager-ambient-checkout-stale-on-main-behind-develop-1452.md`).
