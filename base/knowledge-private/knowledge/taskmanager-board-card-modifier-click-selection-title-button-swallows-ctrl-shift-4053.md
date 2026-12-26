---
title: TaskManager board cards - Ctrl/Shift+click selection is swallowed by the title button, so the advertised multi-select shortcut misses the biggest surface of the card
source: JengoWork task 4053 (shift-select a range of task cards in a swimlane), refined 2026-09-24
type: pattern
date_integrated: 2026-09-24
tags: [taskmanager, board, multi-select, shift-click, card, dnd-kit, refinement]
relevance_to_jengo: taskmanager IS JengoWork. Anyone touching board selection (range select, select-all, bulk actions) must know where clicks are eaten before they reach the card's selection handler.
---

# Board card selection wiring (frontend/src/BoardView.tsx, origin/develop @ 2026-09-24)

## What exists (tasks 627 + 1734, both done)
- `selectedIds: Set<number>` in `BoardView`, `toggleSelect(itemId)` (pure toggle, no anchor, no event arg).
- Two ways in: the `.card-checkbox` label (`onClick` stops propagation, calls `onToggleSelect`) and
  Ctrl/Cmd+click on the card root (`Card` root `onClick`: `if (e.ctrlKey || e.metaKey) onToggleSelect else onOpen`).
- Bulk actions live in the bottom `.selection-bar`: move to lane (`moveSelectedToLane`, appends to lane end),
  delete, cancel. Dragging any card of a 2+ selection moves the whole group (1734).
- Shift+click is NOT handled anywhere: it falls through to `onOpen(item)`. The help dialog advertises only
  `Ctrl+Click - Multi-select cards` (`app.shortcuts.multiSelect`).

## The non-obvious catch
The card root `onClick` starts with `if (target.closest('button,input,label,.card-picker-popover')) return`,
and the title is `<button class="card-title card-title-button">` whose own `onClick` calls `e.stopPropagation()`
and starts inline title editing. The title fills most of the card, so a Ctrl+click on it does NOT toggle selection
(it starts editing); Ctrl+click only works on padding/footer. Any modifier-click feature (Shift range select
included) must handle modifier keys inside the title button and the checkbox label, not just on the card root,
or it silently fails on the surface users actually click.

## Other pieces a range-select needs
- Displayed order per lane is `itemsByLane.get(laneId)` (filters + `sortBy` already applied, PRIORITY_SORTED lane
  kinds re-sorted by score). Range must slice that array, never `items` or raw `position`.
- Anchor = last clicked card id, kept in `BoardView` state, cleared with `setSelectedIds(new Set())`
  (there are several clear sites: Escape effect, cancel button, lanes background click, bulk move/delete).
- Browser text highlighting on Shift+click: prevent with `user-select: none` on `.card` or `preventDefault` on
  `mousedown` when `shiftKey`.
- The checkbox is `<label onClick=stopPropagation><input checked readOnly/></label>`: verify a shift-click there
  toggles once, not twice (label click + synthetic input click).
- Test harness exists: `frontend/src/BoardView.test.tsx` mocks api + dnd-kit + framer-motion and renders the real
  BoardView; `npm test` = `vitest run`. Add range-select cases there; no e2e dir.
- List and Spreadsheet views have no selection at all (`ListRow`, `BoardSpreadsheetView` rows); "task rows" in a
  ticket can be read that way, which would be a much bigger task. Refinement chose board cards (70% confidence).

## Interaction with 4045
Task 4045 (see `taskmanager-board-card-drag-listeners-grip-only-title-click-edit-4045.md`) may shrink the click-to-edit
title into a small icon. If that ships first, the title-swallows-modifier-click catch changes shape; re-read `Card`
before implementing 4053.

## Ops note
`GET /api/v2/list/3/task` returned HTTP 429 (no Retry-After header, several minutes) from this host mid-session while
other agent sessions were active; a background retry loop (`run_in_background`, 20s spacing) cleared it on try 2.
Foreground `sleep`/`Start-Sleep` are blocked by the harness.

## Connections
- `taskmanager-board-card-drag-listeners-grip-only-title-click-edit-4045.md`
- `taskmanager-ambient-checkout-stale-on-main-behind-develop-1452.md` (local checkout was 55 commits behind; read `origin/develop`)
