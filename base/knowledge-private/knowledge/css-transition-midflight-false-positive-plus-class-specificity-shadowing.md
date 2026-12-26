---
title: CSS transition mid-flight false positive + class-selector specificity silently shadowing a "shared" bare-element style fix
source: a client Insights task 869ebn59b (dropdown styling audit), round 2, PR #765, 2026-07-31
type: discovery
date_integrated: 2026-07-31
tags: [css, playwright, verification-methodology, specificity, a client-platform]
relevance_to_jengo: two reusable pitfalls for any future Playwright-based visual/contrast verification and any "add one shared CSS rule instead of per-instance fixes" task
---

# CSS transition mid-flight false positive + class-selector specificity silently shadowing a shared style fix

## Core Claims
1. Toggling a CSS class (e.g. `document.documentElement.classList.add('dark')`) and immediately screenshotting/reading `getComputedStyle` can capture a value mid-`transition`, producing a plausible-looking but entirely wrong "still broken" reading — the element settles to the correct value a few hundred ms later.
2. A "shared style, added once instead of per-instance" CSS fix expressed as a bare-element rule (`select { ... }`) is silently defeated for any element that also carries a class setting the same property, because a class selector always outranks a bare-element selector regardless of source order or intent.
3. Both pitfalls surfaced together while re-investigating a QA bounce (a client Insights task 869ebn59b) that turned out to be correctly diagnosing gap #2, while my own first attempt to reproduce it manufactured a false instance of gap #1 and nearly shipped a fix for the wrong bug.

## Key Concepts
- **Mid-transition read**: measuring/screenshotting a page state change before any CSS `transition-duration` on the affected property has elapsed. `getComputedStyle` returns the live interpolated value at that instant, not the final one.
- **Bare-element rule vs. class rule specificity**: `select { background-color: X }` (specificity 0,0,0,1) loses to `.input { background-color: Y }` (0,1,0,0) on any `<select class="input">`, even when both rules are otherwise "unlayered" (outside any `@layer`) and the bare rule is a deliberate site-wide fix.

## Architecture / Mechanism
On this task, PR #737 added a shared `select { color; background-color }` / `select option { ... }` rule to fix native option-list readability app-wide. It genuinely fixed every *bare* select. But `.input` (the app's standard form-control class, used on ~9 selects) sets its own `background-color: color-mix(in srgb, var(--surface) 75%, transparent)` plus `backdrop-filter: blur(10px)` — a class selector, so it always wins the cascade for `<select class="input">`, meaning PR #737's fix never actually reached those elements. QA (a team member) correctly flagged this via file citations (`ObservationsPage.jsx`) without needing to run a browser.

Chasing this, I built a Playwright harness that toggled `.dark` on `<html>` via JS then screenshotted immediately. It showed the `.input` select rendering a washed-out light-grey box with barely-visible cream text — which read exactly like a production bug (a repaint/invalidation failure tied to `color-mix()` + `backdrop-filter` + runtime class toggling). I built and shipped a CSS fix based on that theory, then re-tested and the "fix" appeared to make no difference. Only re-running through a real `http://` server (not `file://`) with an explicit `waitForTimeout(400)` after the toggle — long enough for `.input`'s declared `transition: background-color 250ms ease` to finish — revealed the ORIGINAL, unfixed CSS also settles to the fully correct dark value. The entire "stuck gray box" was a snapshot taken mid-transition; nothing was actually broken at rest.

## Implications for Jengo
- Any time a Playwright check screenshots or reads `getComputedStyle` right after a class/attribute mutation that could be transitioned (check the CSS for `transition:` on the relevant property), insert a wait ≥ the longest `transition-duration` involved (or explicitly disable transitions for the test) before treating the reading as final. Otherwise a real bug and "I toggled state and looked before the animation finished" are indistinguishable from a screenshot alone.
- When auditing a "shared CSS rule instead of per-instance fixes" claim, don't just confirm the shared rule exists — grep for every class that ALSO sets the same property on the same element type and check specificity. A shared bare-element rule can be quietly dead-on-arrival for the majority of real instances if a common utility class (here, `.input`) always wins.
- Kept the fix anyway (`select.input { background-color: var(--surface); backdrop-filter: none; }`) on its own honest merits — an opaque background is simpler and more portable across browsers than a translucent color-mix + blur composite — but did NOT claim in the PR/ClickUp comment that it fixed a "repaint bug," since that would have been reporting a false finding as verified fact.

## Connections to Existing Knowledge
- `knowledge/a client-platform-native-select-missing-theme-class.md` (869e3bgqz) — an earlier, simpler instance of the same family: shared dropdown fix missing one call site.
- `knowledge/review-verify-dead-code-claim-plus-stale-deploy-adjudication.md` and the broader a client QA-false-bounce cluster — this is the mirror case: QA was RIGHT, my own verification methodology manufactured the false lead, not QA.

## Actionable Takeaways
- Add an explicit "wait out any relevant CSS transition before measuring" step to any future Playwright contrast/visual-regression harness.
- When grepping a codebase for "does the shared style reach every instance," specifically search for sibling classes on the same element type that set the same CSS property — that's the concrete signal a bare-element rule is about to be shadowed.
