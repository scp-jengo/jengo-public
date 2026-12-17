---
title: Tree UI: a row's own icon prefix can silently defeat depth-based indentation
type: pattern
tags: [ui, css, tree-component, verification]
---

# A tree row's own decoration can eat the indent that is meant to show its depth

## The bug

A sidebar folder tree computed each row's indent as `depth * 14 + 8` px, correct and increasing per level. Users still reported "items in a folder have the same indentation as the folder itself." Reading the code did not show the problem.

The real defect: a folder row began with a toggle triangle plus a folder icon, while a board row began with a single icon. The folder's extra glyphs used up almost exactly one indent step of visual width, so a child one level deeper landed at nearly the same x as its parent. The depth math was right; the visible result was flat.

## The fix

Wrap whatever precedes the name (toggle plus icon, or just an icon) in one fixed-width inline-block box (for example 26px). Rows of different kinds at the same depth then always start their text at the same x, and the per-depth padding does its job. Bumping the step from 14 to 18px made the difference more obvious.

## Verification (measured, not reasoned)

Stash the fix, rebuild, start an isolated instance with a throwaway database, script a real 3-level tree with Playwright, screenshot it and measure each row's icon x via `bounding_box()`. Re-run the identical script on the fixed code. The measurements matched the padding formula at every depth, and the screenshots made the before and after obvious.

## Reuse

For any tree or nested-list bug where the indentation math looks correct, check whether different row kinds at the same depth have prefixes of different pixel width (icon only vs toggle plus icon, badge vs none, checkbox vs none). Give every row kind a shared fixed-width prefix slot, and verify with a screenshot and bounding boxes. A passing build and unit tests say nothing about pixel-level regressions.
