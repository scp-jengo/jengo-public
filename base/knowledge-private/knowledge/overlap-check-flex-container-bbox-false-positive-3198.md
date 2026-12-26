---
name: overlap-check-flex-container-bbox-false-positive-3198
description: getBoundingClientRect() overlap checks on a flex/block container can report a false collision because the box spans full width even when the visible content only occupies part of it
metadata:
  type: project
---

Task 3198 (a client Insights, PR #1400, BCC page shield emblem on mobile) asked for a
machine-checkable placement verification: "a Playwright pass at both viewports comparing
the seal's and hero title's `getBoundingClientRect()` to confirm they do not intersect."
Building a live fixture (real theme CSS, real emblem asset, Chromium via Playwright) at
1440px and 390px to verify this independently, the first pass reported the seal
overlapping `.bdb-cat-hero__stats` (the hero stat numbers) and the next section's
"principle" eyebrow, at BOTH viewports.

Both were false positives. `.bdb-cat-hero__stats` is `display:flex` with
`justify-content` left at its default (`flex-start`) and no explicit `width` - as a
block-level flex container it stretches to fill its parent (`.bdb-cat-hero__inner`,
`width:100%`), so its `getBoundingClientRect()` spans nearly the full hero width even
though the two actual stat items only occupy the left ~250px. Checking the CONTAINER's
box against the seal (which sits at the right edge) reports overlap; checking the
CHILD stat-item `<div>`s individually (`.bdb-cat-hero__stats > div`) shows zero overlap,
matching the real visual layout. Same shape for the "principle" eyebrow: a plain
`display:block` `<div>` (no `display` override) fills its container's full width
regardless of how short its text content is - `document.createRange().selectNodeContents
(textNode).getBoundingClientRect()` on the actual text node gave the real, narrow glyph
box, which cleared the seal by ~1000px horizontally on desktop.

**Why:** A block-level or default-aligned flex container's bounding box is not the same
as its visible content's bounding box. CSS block/flex layout fills the parent's inline
size by default; the visual content inside can be far narrower and left-aligned. An
overlap check built naively against `container.getBoundingClientRect()` will flag
collisions that never actually render, specifically whenever the "other" element sits at
the opposite (right/bottom) edge of the same shared parent.

**How to apply:** When writing (or manually running) a `getBoundingClientRect()`
intersection check for a UI collision task, target either (a) the smallest child element
that actually wraps the visible content (the individual stat-item divs, not their flex
parent), or (b) a `Range` over the actual text node for pure-text elements, not the
enclosing block. This applies broadly to any a client Insights hero/stats layout using
`.bdb-cat-hero__stats`-style flex rows, and to any bare `<div>` eyebrow/label pattern
across the theme. The task's own named AC element (here, `.bdb-cat-hero__title`, an
`<h1>` with real, wide content) is much less likely to trip this, but any short-text
sibling in a wide block container is a candidate. See
[[a client-insights-bcc-emblem-stale-meeting-premise-3198]] for the rest of this task's
context.
