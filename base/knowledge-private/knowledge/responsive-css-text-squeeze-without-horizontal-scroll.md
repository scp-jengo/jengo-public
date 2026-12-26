---
title: Responsive CSS text-squeeze bugs don't always trigger horizontal scroll
type: pattern
date_integrated: 2026-08-08
tags: [css, flexbox, responsive, verification, playwright, headless]
relevance_to_jengo: changes how mobile-responsive DoD items should be verified in headless orchestration sessions
---

# Responsive CSS text-squeeze bugs don't always trigger horizontal scroll

## Core Claims

1. A flex row with several fixed-width/flexShrink:0 siblings and one `flex:1; minWidth:0` content
   column degrades gracefully from the browser's point of view even when the content column is
   squeezed to a few dozen pixels — text still wraps normally (word-by-word, or character-by-
   character with long unbreakable tokens), so `document.documentElement.scrollWidth >
   document.documentElement.clientWidth` stays `false`. There is no horizontal scroll to detect.
2. This means the cheap, scriptable overflow check (`scrollWidth`/`clientWidth` comparison) is
   necessary but not sufficient evidence a "make this responsive" DoD item is met. It only catches
   the case where content refuses to shrink (fixed-width images, `white-space: nowrap` blocks,
   unbreakable long words); it says nothing about content that technically fits by wrapping into an
   unreadable vertical stack.
3. A real screenshot at the target viewport width is the only reliable oracle for "is this readable",
   not just "does this overflow".

## Key Concepts

- **Flex-basis-100% wrap trick**: giving one child of a `flex-wrap: wrap` container `flex-basis: 100%
  !important` (plus reordering via CSS `order` if it needs to move earlier/later than its DOM
  position) forces that child onto its own full-width line, while its siblings pack normally on the
  line(s) around it. Useful when JSX restructuring is undesirable — the fix is pure CSS + a
  className hook, no component tree changes.
- Overriding any property also set via an inline `style={{...}}` attribute from an external
  stylesheet requires `!important`, regardless of stylesheet load order — inline style specificity
  always wins over any class selector otherwise.

## Architecture / Mechanism

The concrete case: a coach-facing training-list row (`BeheerRij` in `Trainingen.tsx`) laid out as
`display:flex` with four children — a fixed 52px date block, an auto-width type-pill badge, a
`flex:1; minWidth:0` title+meta content div, and a fixed ~102px block of 3 action buttons. At
390px viewport width, after subtracting row padding (40px) and the three fixed/auto siblings
(~217px combined with gaps), the content div was left with roughly 39px of real estate — enough
for flexbox to consider the layout "resolved" (no overflow), but the meta line
(`"10:00 · 3 uur · Steenwijk · max. 8"`) wrapped into 5+ single-word lines, visually unreadable.
`scrollWidth`/`clientWidth` reported equal at every viewport tested; the bug was invisible to that
check and only showed up in a rendered screenshot.

Fix: add `className`s to the row and its four children (they were inline-styled, so the project's
existing `@media (max-width: 900px)` block in `mobiel.css` couldn't reach them at all — a
prerequisite gap, not the layout bug itself), then in the media query set the row to
`flex-wrap: wrap !important`, give the content div `flex: 1 1 100% !important; order: 5 !important`
so it wraps to its own full-width second line, and `margin-left: auto !important` on the actions
block so it stays visually grouped with the date/type-pill on line 1.

## Implications for Jengo

For any ClickUp task whose DoD says "responsive on mobile" / "doesn't scroll horizontally" /
similar: run the `scrollWidth > clientWidth` check as a fast smoke test, but always follow it with
an actual screenshot comparison (baseline vs. target width) before claiming the DoD item is met.
Absence of horizontal scroll is not evidence of readability. This is a stricter version of the
`headless-verify-json-contract-via-seeded-throwaway-db-instead-of-browser.md` family of patterns in
`{SYSTEM_PRIVATE}/CLAUDE.md`'s Debugging & Testing list — those apply when the change is provably a
pure JSON-contract/auth-gate question with no rendering complexity; a flexbox reflow task is
exactly the kind of "layout/interaction complexity" that list explicitly carves back out as still
needing a real render.

## Connections to Existing Knowledge

- `headless-orchestration-no-browser-mcp-transient-playwright-install.md` — the transient
  `npx playwright install chromium` + local `npm install --no-save playwright` pattern used here to
  get real screenshots in a headless `--print` session with no Browser MCP available.
- `headless-verify-json-contract-via-seeded-throwaway-db-instead-of-browser.md` — the sibling
  pattern for when a browser genuinely isn't needed; this document is the "when it still is" half.

## Actionable Takeaways

- When diagnosing a "cramped on mobile" complaint, don't trust that the DoD's own framing (e.g. "de
  balk valt buiten het scherm" / "the bar goes off-screen") accurately describes the actual failure
  mode. In this task the coach statistics bar (explicitly named as broken in the description) turned
  out to already render fine via its existing inline `flexWrap: wrap`; the real, undocumented bug
  was one component over, in the training-row layout the description only vaguely gestured at via
  "text gets squeezed" for a different element (the date block). Screenshot everything named in the
  DoD before assuming the prose accurately located the bug.
- The flex-basis-100%-plus-order wrap trick is a good default reach for "this flex row has too many
  siblings crowding the one flexible column" bugs when you want a minimal, className-only diff
  instead of restructuring JSX into a grid.

## Update 2026-09-16 (task 3544, JengoMail "responsive mobile UI", PR #36) — a distinct sibling bug the scrollWidth check misses, and a scriptable audit that catches it

A second, distinct failure mode also invisible to `document.documentElement.scrollWidth >
document.documentElement.clientWidth`: a non-wrapping flex row (`.chat-input`: a mode-`<select>`,
a `flex:1` textarea, an icon button, and a Send button) pushed its last child — the Send button —
entirely outside the viewport (its `getBoundingClientRect().right` was ~45-60px past the 375/430px
viewport edge). This did NOT show up as document-level horizontal scroll because the row's
ancestor (`.content`) has `overflow: hidden`, which silently clips the overflow before it can
propagate up to `document.documentElement.scrollWidth`. So there are now two confirmed sibling
bugs this one cheap check misses for opposite reasons: (1) content wraps and "fits" but becomes
unreadable (the original finding above), and (2) content doesn't wrap and gets bodily clipped off
by an ancestor's `overflow: hidden` — invisible AND unclickable, but the page itself never scrolls.

**A screenshot does catch case (2)** (the clipped button is visibly missing/cut off at the
screenshot's edge) — consistent with this doc's original "always follow with a screenshot"
takeaway — but eyeballing screenshots doesn't scale past a handful of views/widths. The scriptable
complement that catches both cases without a human looking at every screenshot: query every
interactive element (`button, input, select, textarea, a`), compute `getBoundingClientRect()` for
each, and flag any whose `right > viewportWidth` or `left < 0` — while excluding elements nested
inside an ancestor that has its own legitimate `overflow-x: auto/scroll` AND is actually
overflowing (e.g. a horizontally-scrollable tab strip or day-strip; those are intentional and
shouldn't be flagged). Run this across every view × every target width (this task used
375/430/768) in one pass; it turns "did I remember to look closely at this one screenshot" into a
single boolean per view/width, and it's what actually caught the Send-button bug here (the
overflow-check alone reported `true`/clean for the same page). Fixed by adding `flex-wrap: wrap`
to `.chat-input` plus `flex-basis: 100%` on the textarea so it claims its own row before the
trailing buttons wrap to a line of their own — the same "give the flexible child a forced-wrap
via flex-basis" family of fix as the original finding, just applied to a "doesn't wrap at all" bug
instead of a "wraps but squeezes" one.

### Updated Actionable Takeaway

For any headless verification of a "make this responsive" DoD, run BOTH checks, not just the
`scrollWidth` one: (a) the document-level overflow check (catches nothing on its own, but is free)
and (b) a per-interactive-element bounding-rect audit for clipping past the viewport edge (catches
the "silently absorbed by an ancestor's `overflow:hidden`" class of bug this check family
otherwise misses entirely). Take real screenshots too, per the original doc — the two automated
checks and the screenshots each catch a different failure shape; none of the three alone is
sufficient.
