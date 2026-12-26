---
title: A mobile-responsive PR's new @media block can miss a task-named component that uses a different, older CSS class family
source: JengoWork task 1333, PR #43 (<github-org>/taskmanager)
type: pattern
date_integrated: 2026-09-03
tags: [code-review, responsive-css, verification, taskmanager, react]
relevance_to_jengo: Adds a reusable review check for "make X responsive" tasks across any repo — the same class of gap as the TWIN-ENTITY-EDITOR-ASYMMETRIC-FIX and SIBLING-SAVE-PATH-SHARES-UNFIXED-BUG checks already in the review checklist, applied to CSS/layout instead of save-path logic.
---

# Responsive-fix PR misses a task-named component using a different CSS class family

## Core Claims

1. A "make the app responsive on mobile" task frequently names specific UI surfaces
   explicitly in its own prose (e.g. "Modals/TaskEditor full-screen op mobiel").
2. An implementer's new `@media (max-width: 768px)` block naturally covers the CSS
   classes used by whatever they edited directly (`.modal`, `.modal-backdrop`,
   `.sidebar`, `.topbar`) — the shared classes most components in the app already use.
3. A component built by an EARLIER, unrelated task can use its own entirely different,
   never-touched class family (`.task-editor-overlay`, `.task-editor-body`,
   `.task-editor-lanelist`) even though it serves the exact same purpose (a fullscreen
   detail editor) and is explicitly named in the current task's own acceptance criteria.
4. Because the new mobile media query never references that class family at all, the
   component is invisible to both a diff read (nothing changed there) and a build/test
   pass (nothing broke). Only a live layout measurement at the target viewport width
   catches it.

## Concrete Case (task 1333, PR #43)

TaskManager's `TaskEditor.tsx` ("Fullscreen task editor — replaces the old small
popup") was built by an earlier task (1135/1140) and uses `.task-editor-overlay` /
`.task-editor-body` / `.task-editor-lanelist` / `.task-editor-detail` — none of which
match the shared `.modal-backdrop`/`.modal` pattern every other modal in the app uses
(`ApiKeysModal`, `BoardAccess`, `GateBlockedDialog`, `LaneSettings`, `RoleSettings`).

PR #43's new mobile CSS correctly made every `.modal-backdrop`/`.modal` consumer
full-screen at ≤768px, and the task's own acceptance criteria explicitly said
"Modals/**TaskEditor** full-screen op mobiel" — but the PR's `@media` block never
touched `.task-editor-*` at all. Live-measured at a 360px viewport (real Chromium via
Playwright, real compiled CSS from `npm run build`, a static fixture reproducing the
component's actual JSX structure): `.task-editor-lanelist` kept its fixed `width: 260px`
sitting beside `.task-editor-detail`, leaving only 100px for the actual task content —
unusable, not "full-screen."

The same PR also had two smaller misses of the identical root shape: the topbar's
mobile compression was CSS-only trimming (`max-width`, smaller `padding`) rather than
the explicit "in een overloop-menu" (overflow menu) the task asked for — confirmed via
live `scrollWidth`/`clientWidth` measurement to actually overflow horizontally at 360px
(53px for a non-admin viewer, 216px for admin); and the new `min-height: 40px` touch-
target rule didn't even apply to the hamburger button or role-picker `<select>` (measured
26px / 28.6px tall live), besides using 40px instead of the task's explicit ≥44px.

## Implications for Jengo

When reviewing a "responsive"/"mobile-friendly" PR:
1. Read the task's own prose for every UI surface it names explicitly, not just what the
   diff touches.
2. For each named surface, grep its actual rendered class names (not the shared
   `.modal`/`.btn` classes elsewhere in the same file) and check whether the new
   `@media` block references THAT class family specifically.
3. Don't stop at "the build is clean and CSS parses" — a `scrollWidth > clientWidth`
   check plus `getBoundingClientRect()` on the actual compiled CSS (via a throwaway
   static HTML fixture reproducing the real JSX markup, loaded with the real built CSS
   file, driven by transient Playwright) is cheap, real evidence, and catches both
   "still overflows" and "component X's new rule never reaches its own primary control"
   (e.g. a `min-height` rule on `.btn` that never covers `.hamburger`).
4. A component's structural age (built by an earlier, unrelated task) is itself a
   signal to check separately — new-feature CSS additions are scoped to what the
   implementer touched, not to everything the task's own prose lists.

## Connections to Existing Knowledge

Same underlying shape as `TWIN-ENTITY-EDITOR-ASYMMETRIC-FIX CHECK` and
`SIBLING-SAVE-PATH-SHARES-UNFIXED-BUG CHECK` (both in the review checklist embedded in
JengoWork/ClickUp review prompts) — a fix applied to one implementation of a UI pattern
silently doesn't reach a parallel/sibling implementation using different plumbing.
Also related to `responsive-css-text-squeeze-without-horizontal-scroll.md` (the inverse
symptom: no overflow, but squeezed unreadable text) — together these say "verify actual
computed layout at the target viewport, never infer responsiveness from the CSS diff
alone."

## Actionable Takeaways

Add a "RESPONSIVE-FIX-NAMES-COMPONENT-BUT-DIFFERENT-CSS-FAMILY-UNTOUCHED CHECK" to the
review checklist pattern library: for any "make X responsive" task, cross-reference
every UI surface named in the task's own prose against the new `@media` block's actual
selector list, not just against what the diff's changed files happen to include.
