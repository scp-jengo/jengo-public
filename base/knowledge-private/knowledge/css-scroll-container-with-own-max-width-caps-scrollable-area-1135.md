---
title: a CSS overflow:auto container that ALSO carries its own max-width caps the real scrollable area, not just the visual column width
source: JengoWork task 1135 (taskmanager, Batch Review), testing-failed round 3, 2026-09-05
type: pattern
date_integrated: 2026-09-05
tags: [css, layout, horizontal-scroll, overflow, react, taskmanager]
relevance_to_jengo: generic frontend layout anti-pattern, not taskmanager-specific — worth
  recognizing on any "fixed-width centered column that also scrolls" component across projects.
---

# The dual-role scroll-container/max-width-column CSS anti-pattern

## Core Claim

Putting BOTH `overflow: auto` (or `overflow-x`) AND a visual `max-width` on the SAME element
does not just constrain how wide the CONTENT looks — it also caps how wide the SCROLLABLE
VIEWPORT is. If a descendant element is wider than that max-width (a flex row with several
fixed-min-width children that doesn't wrap, e.g.), the resulting horizontal scrollbar only has
`(child width - max-width)` pixels of real scroll distance — often just 10-20px — which reads
to a user as "there's a scrollbar but it barely moves" / "the area is too small", not as an
overflow bug per se.

The fix is to split the two roles onto two nested elements:
- **Outer**: the actual scroll container — `overflow: auto`, full available width (or `flex:
  1`), no `max-width`.
- **Inner**: a plain block — `max-width: <n>px; margin: 0 auto;` — that visually centers
  content but imposes NO scroll boundary of its own; if a descendant still overflows this
  inner box, it just visually extends past it (not clipped, not scrolled) as long as the OUTER
  container has room, which it almost always does since it isn't itself width-capped.

## Confirmed Instance

taskmanager's Batch Review screen (`BatchReview.tsx` / `.batch-body` in `App.css`) had exactly
this bug: `.batch-body` was simultaneously the `overflow: auto` scroll container AND carried
`max-width: 760px; width: 100%; margin: 0 auto`. A row inside the shared `TaskDetailPanel` (the
AI-confidence-pipeline / Automated-check rows — several `<label>`s in a non-wrapping flex row,
each with a `<select>`/`<input>` that has its own minimum content width) is slightly wider than
760px at ordinary window sizes. The sibling screen, `TaskEditor.tsx`, renders the IDENTICAL
`TaskDetailPanel` content but never showed this bug, because its own scroll container
(`.task-editor-detail`) carries NO max-width — only its inner wrapper
(`.task-editor-detail-inner`) does — so the same overflowing row just extends into the wider
pane (which has 260px lanelist + 320px chat subtracted, but is still comfortably wider than
760px) without ever reaching a scrollbar.

The reported symptom ("I now see a horizontal scrollbar, the horizontal area is too small")
is the tell: a REAL overflow bug reads as "content is cut off" or "scrollbar barely moves";
"scrollbar exists but area is small" specifically points at a scroll viewport that's narrower
than it needs to be, not at oversized content.

## Architecture / Mechanism

```css
/* BEFORE — dual role on one element: scroll viewport IS capped at 760px */
.batch-body { flex: 1; overflow: auto; max-width: 760px; width: 100%; margin: 0 auto; padding: 1.25rem; }

/* AFTER — split into scroll container (full width) + centered inner column */
.batch-body { flex: 1; overflow: auto; padding: 1.25rem; }
.batch-body-inner { max-width: 760px; margin: 0 auto; }
```

Diagnosis technique that generalizes: measure `el.scrollWidth` vs `el.clientWidth` on the
SCROLLING element specifically (not a random ancestor/descendant) via
`page.eval_on_selector('.the-scroll-container', 'el => el.scrollWidth')` in Playwright, or
`document.querySelector(sel).scrollWidth` in devtools. If they're unequal and the element also
has an explicit `max-width` matching the visually "too small" scroll area's width, this
anti-pattern is confirmed; the fix is the split above, not shrinking the overflowing content.

## Implications for Jengo

- When a "horizontal scrollbar looks too small / doesn't scroll far" bug is reported (as
  opposed to "content is cut off with no scrollbar at all", which is the opposite/companion bug
  — see [[taskmanager-task-editor-overflow-flexbox-minheight-667]] for the vertical version of
  THAT one), check whether the scrolling element itself carries a `max-width`/fixed `width`
  alongside its `overflow: auto` — that's a stronger first hypothesis than "some child is too
  wide" alone, since two sibling screens rendering identical content can differ ONLY in which
  element holds which CSS role.
- The general architecture rule this confirms: whenever a component needs BOTH "scroll the
  overflow" and "center content at a max width", that's two roles and belongs on two elements,
  never one — regardless of framework. This is a plain-CSS insight, not React-specific, so it
  applies to any project using a similar "centered column that scrolls" pattern.

## Connections to Existing Knowledge

- [[taskmanager-task-editor-overflow-flexbox-minheight-667]] — the vertical-overflow sibling
  bug (content clipped with no scrollbar at all, fixed via `min-height: 0` + `overflow: hidden`
  on a flex ancestor). Different mechanism, same family: two screens sharing content but
  differing in a wrapper element's CSS silently drift apart until a live testing round catches
  the one that was never fixed.
- [[taskmanager-develop-is-trunk-main-is-stale-deploy-line-reconciled-1135]] — the deploy-drift
  half of this same task's testing history; unrelated mechanism, same underlying task.

## Actionable Takeaways

1. Never combine `overflow: auto`/`overflow-x` with a `max-width` intended purely for visual
   centering on the same element — split scroll-container and centered-inner-column into two
   elements from the start, on any new "centered scrolling column" component.
2. When two sibling screens render the same shared component but only one reports a
   scroll-area bug, diff the WRAPPER css of each screen (not the shared component) first — the
   shared content is (by definition) identical, so the bug lives in whichever screen's wrapper
   differs.
3. `scrollWidth` vs `clientWidth` on the specific scrolling element, not a generic
   `document.documentElement` check, is the fast way to confirm this in Playwright/devtools.
