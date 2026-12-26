---
title: Tree UI — a folder's own toggle/icon prefix can silently defeat depth-based padding
source: JengoWork task 1550 (TaskManager, "Folder tree: fix indentation so folder contents render as a real tree")
type: pattern
date_integrated: 2026-09-05
tags: [taskmanager, ui, css, tree-component, indentation, verification-technique]
relevance_to_jengo: Applies to any tree/nested-list UI Jengo builds or fixes (sidebars, org
  charts, file browsers, comment threads) — a "looks flat" bug report can be structurally
  correct depth math hiding behind decorative glyphs, not a math bug at all.
---

# A tree row's own decoration can eat the very indent gap meant to show its depth

## The bug

TaskManager's sidebar folder tree (`Sidebar.tsx`) computed each row's indentation as
`depth * 14 + 8` px — mathematically correct, unambiguous, increasing per nesting level.
Yet users reported "items in a folder have the same indentation as the folder itself."
The code review alone (reading the JSX/CSS) did not surface the bug; the padding formula
looked fine on paper.

The real defect: a folder row's own visible content was `{'▾' | '▸'} 📁 {name}` (toggle
triangle + folder emoji + name), while a board row's content was just `▦ {name}` (one
icon, no toggle). The extra glyphs in a folder's own prefix consumed almost exactly one
indent step (14px) of *visual* width — so a child board one depth deeper, whose row
padding was +14px versus its parent, had its icon land at nearly the same x-coordinate as
the parent folder's icon. The depth math was right; the *visible result* was flat,
because two different row "kinds" (folder vs. board) had prefixes of different pixel
width competing with the one thing supposed to communicate depth (padding).

## The fix

Decouple prefix width from prefix content: wrap whatever glyphs precede the name (toggle
+ icon for a folder, or just an icon for a board) in a single fixed-width inline-block
box (`.tree-prefix { width: 26px; margin-right: 3px }`). Now a folder and a board *at the
same depth* always start their name text at the exact same x, regardless of how many
glyphs either one's prefix contains. Once that confound is removed, the existing
per-depth padding step does its actual job — bumped 14px→18px here just to make the
per-level difference more visually obvious once it was no longer being partially
cancelled out.

## How this was verified (not just reasoned about)

Code-review reasoning about pixel widths is not proof — font rendering, emoji width, and
box-sizing all matter and are easy to get wrong by eye. This was confirmed empirically:
`git stash` the fix, rebuild, spin up an isolated dev-bypass instance (own port, own
throwaway SQLite), Playwright-script a real 3-level folder tree (root folder → subfolder
→ board, plus a sibling board at each of the first two levels), screenshot it, and
measure each row's icon bounding-box x via `page.locator(...).bounding_box()`. Then
`git stash pop`, rebuild, re-run the identical script against the fixed code. The two
screenshots made the bug and the fix undeniable at a glance (three different depths
visually indistinguishable before; a clean, consistent step after), and the bounding-box
numbers matched the padding formula exactly at every depth in both versions — turning
"I think this is right" into "I measured that this is right."

## Reuse

For any tree/nested-list bug report where the indentation math already "looks correct"
in the diff: don't stop at reading the formula. Check whether different row *kinds* at
the same logical depth have prefixes of different pixel width (icon-only vs.
toggle+icon, badge vs. no-badge, checkbox vs. no-checkbox) — that's the actual class of
bug, and it's invisible to a pure code read. Fix by giving every row kind's prefix a
shared fixed-width slot, independent of depth padding. Verify with a real screenshot +
bounding-box measurement, not just the build/test suite (a build/vitest pass proves the
JSX compiles and doesn't crash — it says nothing about pixel-level visual regressions).

## Connections

[[taskmanager-folder-tree-verification-869efqmjq]] — same feature area (TaskManager's
folder tree), different concern: that doc verifies functional CRUD correctness
(nest/move/delete-reparent) via curl with no browser tool; this doc is a purely visual
regression that curl-only verification structurally cannot catch, since it requires
seeing rendered pixel positions.
