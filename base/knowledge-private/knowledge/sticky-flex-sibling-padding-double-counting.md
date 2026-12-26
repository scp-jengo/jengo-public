---
title: Manually reserving space for a sticky/static flex sibling double-counts its height
source: task 869ea1dek (a client Insights, Manager Timeline mobile layout, v3 round)
type: pattern
date_integrated: 2026-07-29
tags: [css, flexbox, sticky-header, react, layout, verification-gate]
relevance_to_jengo: "A defensive-looking fix (measure a header's height, pad the content below it by that amount) is actually a bug when the header is a normal flex/block sibling rather than an overlay. This is exactly the kind of code that LOOKS more robust in review than the simple version, so it needs to be recognized on sight, not just when it happens to break something."
---

# Sticky/static flex-sibling padding double-counting

## Core Claims

1. `position: sticky` (and plain static/relative) elements stay in the normal document
   flow — they reserve their own box just like a non-positioned element. A sibling
   below them in a flex/block container is automatically pushed down by the sticky
   element's actual rendered height; nothing else needs to account for that height.
2. Only `position: fixed` and `position: absolute` remove an element from flow. Only
   *those* require a sibling/ancestor to manually reserve matching space (padding,
   margin, or an explicit spacer) so content doesn't render underneath them.
3. Adding `paddingTop: headerHeight` (measured live via `ResizeObserver`) on a flex
   sibling that sits *below* a `sticky`/static header double-counts the header's
   height: the flex layout already pushed the sibling down by that amount, then the
   padding pushes it down by the same amount again. The visible symptom is wasted
   vertical space — on a small mobile viewport this can be the entire difference
   between "4 cards fit on screen" and "only 2 cards fit."
4. This bug is easy to miss in review because the code reads as *more* careful, not
   less — a `ResizeObserver` tracking the header's real height, applied defensively
   "in case the header's row count changes," looks like solid engineering. The actual
   defect (unneeded because sticky already handles it) only shows up as a layout
   density regression, not a crash or an overlap.

## Key Concepts

- **Flow-participating vs. flow-removed positioning**: `static`, `relative`, and
  `sticky` all participate in normal layout flow (the element's box is part of the
  parent's content height/width calculation). `fixed` and `absolute` are removed from
  flow (the element's box does not affect sibling layout at all).
- **Defensive-looking bug**: extra code that measures/compensates for something the
  layout model already handles for free. The fix is not "add more compensation
  logic," it's "delete the compensation logic and trust the layout."

## Architecture / Mechanism

The original (buggy) version, from `Timeline.jsx` v3 round 1:

```jsx
const headerRef = useRef(null);
const [headerHeight, setHeaderHeight] = useState(0);
useEffect(() => {
  const el = headerRef.current;
  const observer = new ResizeObserver((entries) => setHeaderHeight(entries[0].contentRect.height));
  observer.observe(el);
  return () => observer.disconnect();
}, []);

// ...
<div ref={headerRef} className="sticky top-0 z-20">...</div>
<div style={{ paddingTop: `${headerHeight + 16}px` }}>...entries...</div>
```

`headerRef`'s div and the entries div are plain flex siblings inside the same
`flex flex-col` parent — the header is `position: sticky`, which still occupies its
box in flow. The entries div is therefore *already* positioned directly below the
header's real rendered bottom edge, with zero extra code. Adding
`paddingTop: headerHeight + 16` shoves it down by the header's height *again* —
wasting exactly one header's worth of vertical space, invisible on a spacious
desktop viewport but the difference between 4 and 2 visible cards on an iPhone SE.

The fix: delete the `ResizeObserver`/`headerHeight` state entirely, replace the
computed `paddingTop` with a small constant gap:

```jsx
<div className="sticky top-0 z-20">...</div>
<div className="pt-2 md:pt-4">...entries...</div>
```

The `ResizeObserver` pattern IS correct and necessary in the adjacent, different
case of an element that visually overlaps rather than displaces — e.g. a `fixed`
composer bar at the bottom of the viewport needs its measured height applied as
`paddingBottom` on the scrollable content above it, precisely because `fixed`
removes it from flow.

## Implications for Jengo

Before adding or keeping a "measure sibling X's height, apply as padding on sibling
Y" pattern: check whether X is actually removed from flow (`fixed`/`absolute`).
If X is `sticky`/`static`/`relative`, the padding is very likely double-counting —
delete it rather than trusting that "measuring the real height" makes it safe.

This is also a live-verification lesson: the bug did not show up as a crash, a test
failure, or a horizontal-scroll issue — every one of those checks passed clean. It
only showed up as a card-count shortfall against an explicit numeric acceptance
criterion ("4 cards visible on an iPhone SE"), which required actually measuring
rendered element positions in a real browser, not just checking for the absence of
errors. A UI verification pass that only checks "does it render without throwing"
will pass code with this exact bug.

## Connections to Existing Knowledge

- Complements [[playwright-mock-route-order-and-css-transition-timing]] — that doc
  covers how a verification *script* can silently check the wrong thing; this one
  covers how the application code under test can look more correct than it is. Both
  came from the same task (869ea1dek) one round apart (v2 round wrote the mocking
  doc, v3 round hit this one) — a reminder to grep `jengo-knowledge-private/knowledge`
  for the task's own repo/component name before writing a fresh verification script
  from scratch, since a prior round on the *same* task had already hit and documented
  an adjacent pitfall.

## Actionable Takeaways

1. When reviewing or writing a "track element X's height, apply to sibling Y as
   padding/margin" pattern, first check X's `position`. `fixed`/`absolute` → the
   compensation is likely necessary. `sticky`/`static`/`relative` → it is very likely
   redundant and should be deleted.
2. Numeric layout acceptance criteria ("N items visible without scrolling", "footer
   height ≤ X% of viewport") require measuring actual rendered `getBoundingClientRect()`
   positions in a real browser check — a check that only verifies "renders without
   error" or "no horizontal scroll" will not catch a double-counted-padding regression.
3. Before writing a new Playwright verification script for a task, grep
   `jengo-knowledge-private/knowledge` for the task's own ID and repo/component name —
   an earlier round on the same task may have already documented a scripting pitfall
   worth avoiding on the first attempt instead of rediscovering it.
