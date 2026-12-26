---
name: marketing-machine-lou-5037-mobile-polish-refined-flat-grid-37px-cards-5040-overlap
description: Why the Marketing Machine (Lou) Brand Strategy map is unusable on a phone (flat 7-column grid, ~37px cards at 390px) and which sibling task touches the same page; task 5037 refined 2026-10-07
metadata:
  type: project
---

# Marketing Machine (Lou) 5037: phone polish refined (2026-10-07)

## Core Claims

1. **Root cause on the map is structural, not a missing breakpoint.** `BrandMapPage.tsx` renders ONE flat
   CSS grid: a domain row, a group row, then all 14 block cards, each placed with an inline
   `gridColumn: span N`. The only media query in `frontend/src/pages/brand.css` is `max-width: 900px`,
   which just drops the grid from 14 to 7 columns (direction 4+3, expression 2+3+2). At 390px that is
   (390 - 48 padding - 6 x 14 gaps) / 7 = about 37px per block card, with 10.5px uppercase labels and 1.5px
   letter-spacing. Numbers are computed from the CSS, not screenshotted yet.
2. **Stacking per group cannot be done with CSS alone on the current DOM**, because group headers and block
   cards are separate sibling rows. Options for the implementer: per-group `order` via an index variable
   (visual order then differs from focus order) or a mobile-only stacked list. Wrapping each group's blocks
   in a container would change the desktop grid, so desktop output must be checked pixel-for-pixel.
3. **The block page and wizard have no responsive rules at all.** They rely on inline `style` props (flex rows,
   `whiteSpace: 'nowrap'` on the guided banner), which a media query cannot override without `!important`
   or moving them to classes.
4. **Overlap with task 5040** (same board, todo): it regroups the Generate / Store / Next controls on the
   block page. A sticky mobile confirm bar should reuse that grouping; whichever PR merges second rebases.
   5042 (consistent UI language) touches the same strings.
5. The local `<jengo-root>-knowledge` checkout was 23 commits behind `origin/develop` and on a
   `reconcile/...` branch; the refinement read files with `git show origin/develop:<path>`.

## Implications for Jengo

- A responsive DoD must be proven with a real screenshot at the target viewport, not just a
  `scrollWidth <= innerWidth` check (see the responsive text-squeeze note in system CLAUDE.md): a 37px
  card column overflows nothing yet is unreadable.
- Lou's real-phone check needs the live hostname from task 4959; local Playwright covers the rest.
- Headless recipe for this repo: `jengoknowledge-headless-verify-recipe-plus-urls-env-var-gotcha-4397.md`.
