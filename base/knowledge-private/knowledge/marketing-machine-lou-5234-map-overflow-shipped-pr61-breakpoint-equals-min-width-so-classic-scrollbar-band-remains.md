---
title: Brand map overflow 601-1279px shipped (task 5234, PR #61) - the 1280px breakpoint equals the pyramid's minimum width, so a classic-scrollbar band remains
source: <github-org>/jengo-knowledge PR #61 (task 5234), session 2026-10-10
type: discovery
date_integrated: 2026-10-10
tags: [marketing-machine, jengo-knowledge, css, responsive, media-query, scrollbar, playwright]
relevance_to_jengo: any "no sideways scroll at every width" task on a fixed-column layout; any Playwright width loop
---

# What shipped

PR #61 (task 5234, built on develop after PR #60 / task 5037 merged): below 1280px the Brand Strategy map is the stacked phone layout (rules moved from the 600px query to `max-width: 1279px`, the 900px 7-column query deleted); the `.bs-md` wrap/scroll rules (`overflow-wrap: anywhere`, `pre` scrolls, images scale) are base rules; tables scroll below 1280px only. `tests/e2e_mobile_layout.py` got a 16-width loop (320-1440). Old CSS: 62 loop checks fail; new: 185/185 pass. 1440px screenshots identical except the seeded wide code line, which used to poke ~100px out of the 920px card and now scrolls in its box.

# The non-obvious part: breakpoint = minimum width = zero slack

The 14 `1fr` columns have a min-content floor, so the grid cannot get narrower than 1256px (it overflows its container, and `scrollWidth` reads exactly 1280 at every viewport from 901 to 1279). The root has 24px padding each side, so at a 1280px viewport the grid fits only because it overflows into the right padding and ends flush with the window edge. The ticket's "fine from 1280 up" was measured in headless Chromium, which hides scrollbars.

Consequence: with a classic (non-overlay) vertical scrollbar - 6px in the test Chromium, ~15-17px on Windows desktop browsers - the content area is narrower than the media-query width (media queries include the scrollbar), so for windows 1280 to ~1296px wide whose page is taller than the window the pyramid can scroll sideways by up to the scrollbar width. Measured with `ignore_default_args=["--hide-scrollbars"]` at viewport height 480: scrollWidth 1280 vs clientWidth 1274 at 1280, 1279 at 1285, fine from 1290. WebKit (Playwright) already stacks at 1280 because its media-query width excludes the scrollbar.

Kept at 1280 because the spec says "1280px and wider unchanged"; the PR names raising it to 1304 (24 + 1256 + 24) as a one-number fix in three places (CSS query, `STACK_BELOW` in the test, the comment). Open decision for the owner.

# Reusable rules

- A responsive breakpoint set exactly at a layout's measured minimum width has no room for padding or a scrollbar; add `padding + scrollbar width` or accept (and disclose) the band.
- A width-loop test in default headless Chromium cannot see scrollbar effects; re-measure the edge widths once with `ignore_default_args=["--hide-scrollbars"]` and a short viewport so the page actually scrolls (see `playwright-headless-hide-scrollbars-zeroes-gutter-and-taskmanager-sidebar-drag-resize-shipped-3783.md`).
- A markdown component without `remark-gfm` never renders `<table>`; a table rule is then dormant, so prove it with an injected table, and say so.
- JengoWork board 86 lane path: `todo -> review` is rejected ("not in the allowed transitions"); go `busy`, post a comment after that move, then PUT `review` with `implementation_confidence` (same as the board-37 note in jengo-system-private/CLAUDE.md; see `jengowork-todo-session-must-move-to-busy-first-review-needs-comment-after-busy-4789.md`).

# Connections

`marketing-machine-lou-5234-map-overflow-601-1279-refined-stack-below-1280-depends-on-open-pr60.md` (the refinement this implements), PR #60 / task 5037 (phone layout).
