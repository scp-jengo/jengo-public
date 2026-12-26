---
title: Fixing a mobile touch-target min-width can silently reintroduce horizontal overflow on the narrowest required viewport
source: JengoWork task 1333 (TaskManager board 3, "Mobiel-optimalisatie JengoWork" round 4 fix, PR #54)
type: pattern
date_integrated: 2026-09-05
tags: [taskmanager, jengowork, css, mobile, touch-target, responsive, playwright]
relevance_to_jengo: Two prior review rounds on this exact task (round 1 and round 3) each fixed one mobile requirement in isolation and only checked that one requirement — neither re-ran the full 360px overflow sweep after their own fix, so round 3's fix (44px touch targets) shipped a brand-new 360px overflow that nobody caught until this session.
---

# Touch-target width fixes and 360px layout budget interact

## Core Claims

1. On a mobile topbar/toolbar row whose total content width is already close to the
   viewport budget, giving an icon-only button (no text, sized only by its glyph +
   padding) an explicit `min-width: 44px` for WCAG touch-target compliance can push the
   row's *total* required width over budget, even though the fix is textually a single,
   obviously-correct CSS rule addition (e.g. adding a class to an existing
   `min-width:44px` selector list). The button itself was previously non-compliant at
   ~22px; making it compliant adds real width (here, +22px) that the row had no slack for.
2. This is invisible to a review that only measures the ONE element the finding named
   (`.overflow-btn`'s own width/height) — the fix looks 100% correct in isolation. It
   only surfaces via a full-page `scrollWidth > clientWidth` sweep (or an
   element-by-element `getBoundingClientRect().right > viewport width` scan) run AFTER
   applying the fix, at the exact narrowest required viewport (here, 360px per the
   task's own "Verifiëren op 360px én 768px" requirement).
3. Confirmed concretely on TaskManager's mobile topbar (`frontend/src/App.css`): the
   round-3 review (PR #48, commit f07466c) correctly found `.overflow-btn` was 22px wide
   against a 44px requirement and named the one-line fix (`.hamburger, .sidebar-toggle,
   .md-toolbar-btn { min-width: 44px }` → add `.overflow-btn`). That fix shipped as-is on
   merge, with no re-check of the 360px width budget. Applying it exactly as prescribed
   produces a real ~9px horizontal overflow at 360px (measured via Playwright:
   `scrollWidth` 369 vs `clientWidth` 360, with the overflowing element being the "Log
   out" button in `.user`, not `.overflow-btn` itself — the extra +22px pushed a
   downstream sibling over the edge, not the fixed element).
4. The fix for the fix does NOT mean shrinking the touch target back down (that would
   re-fail the original finding) or hiding/removing content — it means reclaiming layout
   slack elsewhere that doesn't cost a touch target: here, tightening `.topbar`'s own
   `gap`/`padding` on the mobile media query (`.5rem`/`.6rem` → `.3rem`/`.45rem`) freed
   enough room (~13px) to fit both the compliant button AND zero overflow.

## Architecture / Mechanism

The topbar is a `display:flex` row (`hamburger | brand | spacer(flex:1, already
collapsed to 0px) | install-app-button | .user{overflow-btn, logout-button}`). None of
the non-flexible children can shrink below their own min-content width (text buttons need
their text; icon buttons now need their 44px floor) — the only place with real slack once
the spacer hits 0 is the row's own `gap` and `padding`, which don't carry any accessibility
requirement and can be safely reduced.

## Implications for Jengo

- Whenever a review or fix touches a *specific element's* touch-target/min-width/min-height
  rule on a MOBILE layout, re-run the FULL viewport-overflow sweep (not just re-measure the
  one element that was the original finding) before calling the round done — this is a
  cheap addition to the existing dev-bypass + Playwright recipe already documented in
  `taskmanager-local-dev-bypass-auth-playwright-verification.md`.
- The sweep itself is a 3-line `page.evaluate` (see Actionable Takeaways) — cheap enough to
  run on every mobile CSS change, not just ones that look layout-risky.
- This generalizes past TaskManager: any "make element X ≥44px" accessibility fix on a
  tightly-packed row is a candidate for this exact interaction. Treat a `min-width`/
  `min-height` bump on an icon-only control as a layout-budget change, not just a
  single-element style change.

## Connections to Existing Knowledge

- `taskmanager-local-dev-bypass-auth-playwright-verification.md` — the dev-bypass +
  isolated-port + Playwright recipe this verification reused end to end (own port 5837,
  own throwaway SQLite DB, per the 2026-08-17/2026-08-18 addenda). This doc's finding is a
  natural addendum-candidate there but is filed standalone since it's a CSS-interaction
  insight rather than a new verification-mechanics gotcha.
- `[[interactive-session-marker-superseded-by-human-followup-1333]]` — same task; the
  orchestration-process side of this same session (why a "don't pick up via pipeline"
  marker didn't block this fix).

## Actionable Takeaways

1. After any touch-target CSS fix, run this sweep at the narrowest required viewport
   before calling the round verified:
   ```js
   () => {
     const vw = document.documentElement.clientWidth
     return [...document.querySelectorAll('*')]
       .map(el => el.getBoundingClientRect())
       .filter(r => r.right > vw + 1)
       .length === 0
   }
   ```
   (paired with `document.documentElement.scrollWidth <= clientWidth` as a cheap first
   pass — the element-level sweep is only needed to name the actual offender.)
2. When reclaiming layout slack to fix an overflow caused by a legitimate accessibility
   fix, prefer shrinking `gap`/`padding` on the containing row over shrinking any
   individual control — that keeps every touch target intact while still fitting the
   budget.
