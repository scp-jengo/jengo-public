---
title: TaskManager — a task's technical notes cited a CSS class (.modal) that hasn't wrapped the component since a refactor, and position:sticky resolves per-scroll-context automatically
source: JengoWork task 2978 ("Sticky Move to: status buttons"), board 3
type: pattern
date_integrated: 2026-09-09
tags: [taskmanager, css, sticky, shared-component, stale-technical-notes]
relevance_to_jengo: adds a CSS-structure instance to the existing family of "this repo's task technical notes can be stale" findings ([[taskmanager-develop-is-trunk-not-main-despite-task-technical-notes-1008]] covers branch names), and documents a reusable verification/fix pattern for `position: sticky` on a component shared across multiple different scroll containers.
---

# Core Claims

1. Task 2978's own "Technical notes" section named `.modal` (App.css) as
   `TaskDetailPanel`'s scrolling ancestor. That was accurate when originally written but
   went stale after task 1135 turned `TaskDetailPanel` into a shared fullscreen component
   — `.modal` is no longer used to wrap it anywhere in the codebase (`grep -rn
   'className="modal"'` across `frontend/src/*.tsx` turns up only `BatchReview`'s small
   "batch complete" dialog, `BoardAccess`, `GateBlockedDialog`, `LaneSettings` — none of
   which render `TaskDetailPanel`). The real scroll containers are `.task-editor-detail`
   (`TaskEditor.tsx`, the fullscreen per-task editor) and `.batch-body` (`BatchReview.tsx`).
   Same failure family as the branch-name case in
   [[taskmanager-develop-is-trunk-not-main-despite-task-technical-notes-1008]]: a technical
   note is a snapshot at write time, not a live fact — always verify the cited selector/class
   is still where the note says with a fresh `grep`, don't build the fix against the note's
   claim.
2. This didn't block the fix: CSS `position: sticky` resolves against whichever ancestor
   with a real scrolling mechanism (`overflow` != `visible`) is nearest in the DOM, computed
   at render time — it is NOT hardcoded to a specific selector the way the technical note's
   phrasing ("sticky positions relative to the nearest scrolling ancestor, which is `.modal`
   itself") implied. One CSS rule (`.modal-row.quick-transitions { position: sticky; top: 0;
   ... }`) transparently worked correctly in BOTH `.task-editor-detail` and `.batch-body`
   with zero component-specific wiring, confirmed by the sticky row locking to the correct
   (different) pixel offset in each context. Generalizes: when a shared component might be
   mounted under different scroll-container parents in different screens, `position: sticky`
   is often the right tool precisely because it doesn't need to know which one it's in.
3. Verification technique for "does it actually stick, not just have the CSS property":
   sample `bounding_box()` at several `scrollTop` values (not just before/after one big
   jump) — the row's screen-space `y` should decrease in lockstep with `scrollTop` while it's
   still in normal flow, then hold constant once it reaches the scroll container's padding
   edge. A single before/after check at a scrollTop far past the stick point can look
   identical to "the row scrolled away and stopped for unrelated reasons" unless you also
   confirm it holds across several further scroll positions (300→500→700→900→1200 all
   returned the same `y` in this task). Combine with `document.elementFromPoint()` at the
   row's center to prove the opaque background actually occludes scrolled content, since
   `is_visible()`-style checks don't catch a transparent/uncovered pinned bar (same
   "bounding-box occlusion, not is_visible()" principle as
   `taskmanager-local-dev-bypass-auth-playwright-verification.md`'s point 4, applied here to
   the opposite defect — content showing through a "pinned" bar instead of an overlay hiding
   a sidebar).
4. Mobile-specific gotcha in this codebase: the generic `@media (max-width: 768px) { .modal-row
   { flex-direction: column } }` rule applies to EVERY `.modal-row`, including
   `.quick-transitions` — inheriting it unmodified would turn a sticky, height-bounded bar into
   a tall one-button-per-line vertical stack that eats most of a phone viewport while pinned. A
   narrow, scoped override (`.modal-row.quick-transitions { flex-direction: row; align-items:
   center }` inside the same media query) keeps the row a wrapped horizontal strip instead.
   Worth checking for on any future "make X sticky/fixed" task in this file: does X's own class
   already inherit a generic mobile column-stack rule that would make it unreasonably tall once
   pinned?

# Actionable Takeaways

- Don't trust a task's "Technical notes" selector/class citation at face value in this repo —
  grep it fresh before building the fix. This is now a repeated pattern (branch names, CSS
  class ownership); assume any structural claim in a technical note may predate a later
  refactor.
- For a shared React component rendered under different scroll-container parents, prefer
  `position: sticky` over a component-aware/prop-driven pinning solution — it resolves
  per-context automatically.
- Verify "is it sticky" with multiple sampled scroll positions plus an
  `elementFromPoint`-based occlusion check, not a single before/after snapshot.
- Before shipping any new sticky/pinned/fixed element, check whether its own class already
  falls under an existing generic mobile media-query rule that would make it too tall once
  pinned, and scope a narrow override if so.

# Connections to Existing Knowledge

- [[taskmanager-develop-is-trunk-not-main-despite-task-technical-notes-1008]] — the branch-name
  instance of the same "technical notes go stale after a later refactor" pattern.
- `taskmanager-local-dev-bypass-auth-playwright-verification.md` (point 4) — the
  bounding-box-occlusion-over-is_visible() verification principle, reused here in reverse
  (proving a pinned bar DOES occlude, rather than proving an overlay occludes a sidebar).
