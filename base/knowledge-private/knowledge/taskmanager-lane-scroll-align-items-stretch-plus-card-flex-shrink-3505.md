---
title: TaskManager board-lane independent scroll — align-items flex-start blocks percentage max-height, and children need flex-shrink 0
source: JengoWork task 3505 (board 3, TaskManager)
type: pattern
date_integrated: 2026-09-17
tags: [taskmanager, css, flexbox, playwright, verification]
relevance_to_jengo: A task's own pre-written "Technical notes" (usually trustworthy, written by a refinement pass that read the code) can be directionally correct but empirically incomplete — this is a concrete case where following them literally would have shipped a no-op fix, caught only by live browser measurement, not code review.
---

# TaskManager lane scroll fix needed two CSS gotchas the task's own notes missed

## Core Claims

1. The task's technical notes correctly diagnosed the missing `min-height: 0` down the
   `.board`/`.lanes`/`.lane`/`.lane-cards` flex chain, and correctly pointed at the
   already-working `.task-editor-overlay`/`.task-editor-detail` pattern elsewhere in the
   same file as the template to mirror. Applying exactly that (plus `overflow: hidden` on
   `.lane`, `flex: 1` on `.lane-cards`) still did NOT fix the bug — confirmed empirically
   via Playwright, not just by re-reading the notes.
2. Root cause 1: `.lanes { align-items: flex-start }` (chosen deliberately, so short lanes
   hug their own content instead of stretching to the column's full height) means `.lane`'s
   cross-axis size is never "stretched," and a flex item's PERCENTAGE `max-height`/`height`
   only resolves against a stretched cross size — under `flex-start`, `.lane`'s
   `max-height: 100%` silently computes to `none`, no matter how definite `.lanes`'s own
   pixel height is (confirmed via an injected `!important` override forcing `.lanes` to an
   explicit pixel height while keeping `align-items: flex-start`: `.lane` still ignored the
   cap completely).
3. Fix for #2: `align-items: stretch` on `.lanes`. This does NOT make every lane the same
   visible height — this codebase renders each `.lane` inside an anonymous Framer Motion
   wrapper `<div>` (for reorder/enter animations), so `align-items: stretch` stretches that
   WRAPPER to the full column height (making it a valid, definite containing block for
   percentage resolution), while `.lane` itself, as the wrapper's own block child, still
   hugs its natural content height — `max-height: 100%` on `.lane` now finally has something
   real to resolve against, and acts as a true ceiling (short lanes stay short, tall lanes
   cap and scroll internally). Confirmed this asymmetry directly: a short 2-card lane
   measured 252px (not stretched to the 692px column height) while an 18-card lane in the
   same row correctly capped at ~692px with an internal scrollbar.
4. Root cause 2, only visible once #2 is fixed: once `.lane-cards` is a definite-height flex
   container (column direction) whose CONTENT (all the cards) exceeds that height, its
   children (`.card`) are flex items with the DEFAULT `flex-shrink: 1` — and `.card` already
   had `overflow: hidden` set (for its own border-radius clipping), which per the CSS
   Flexbox spec's automatic-minimum-size rule gives it an automatic min-height of 0,
   removing any floor on how far it can shrink. Result: instead of `.lane-cards` clipping
   the excess and scrolling (the intended fix), the flex algorithm SQUASHED every card
   proportionally so all of them together fit the available height — confirmed via
   `scrollHeight === clientHeight` on `.lane-cards` (i.e. genuinely NO overflow, because
   nothing was left over to overflow) even with 18 real cards seeded.
5. Fix for #4: `flex-shrink: 0` on `.card`. After both fixes, `.lane-cards.scrollHeight`
   (1405px for 18 cards) correctly exceeds `.clientHeight` (576px), and scrolling inside it
   moves only that lane's own `scrollTop` — confirmed live via Playwright: scrolling one
   lane left a sibling lane's `scrollTop` at 0 and `document.body.scrollHeight` pinned to the
   viewport height throughout.

## Architecture / Mechanism

The generalizable rule, useful far beyond this one task: **a flex item's percentage
`height`/`max-height`/`min-height` only resolves when that item's own cross-axis size is
"definite" per the CSS Flexbox spec — and stretch (`align-items`/`align-self: stretch`) is
the ONLY thing that makes a flex item's cross size definite when the item's own `height`
computes to `auto`.** `align-items: flex-start`/`center`/`flex-end` all leave the item's
cross size as "auto" (hug content), and a percentage block-size on that item's own children
(or on the item itself, if IT has a percentage `max-height` relative to ITS parent) simply
fails to resolve — not a Chromium bug, standard behavior, confirmed identically via direct
`getComputedStyle()` reads. This is a stricter, less-forgiving variant of the classic
"percentage heights need an explicit ancestor height" rule most devs already know from block
layout — the flexbox version requires stretch specifically, not just "the ancestor's own
computed height happens to be a definite pixel value" (that alone is NOT sufficient, and was
directly disproven here by forcing `.lanes` to an explicit inline pixel height while keeping
`flex-start`, with zero effect on `.lane`'s max-height resolution).

Second, independent rule: **once a flex container's own size is genuinely capped/definite
and its natural content exceeds that size, EVERY child that is itself a flex item will
shrink (via the default `flex-shrink: 1`) unless told not to — `overflow: hidden/auto/scroll`
on the CONTAINER alone is not enough to make the children keep their natural size and let the
excess overflow/scroll.** Any child that should preserve its own size while the exhausted
container's `overflow-y: auto` takes over needs `flex-shrink: 0` explicitly. A child that
already has its own `overflow: hidden` (for an unrelated reason, e.g. border-radius clipping)
is a silent trap here: that `overflow` value ALSO gives it an automatic minimum size of 0 per
spec, removing the one thing (content-based min-height) that would otherwise have partially
resisted the squash.

## Implications for Jengo

- A task's own pre-written "Technical notes" section (usually the product of a prior,
  careful refinement pass) is strong evidence, not proof. When the notes describe a CSS
  layout fix, always verify the literal prescribed change with a live measurement
  (`getBoundingClientRect`/`scrollHeight`/`clientHeight`/`getComputedStyle`) before trusting
  that following it verbatim actually satisfies the Done-when items — especially for
  flexbox, where several independently-plausible-looking mechanisms (percentage resolution,
  flex-shrink, automatic minimum size) can each silently no-op the "obvious" fix.
- The `min-height: 0` chain rule (already well-known in this codebase, e.g. the
  `.task-editor-overlay`/`.batch-overlay` comments) is necessary but not sufficient whenever
  the parent's `align-items` is anything other than `stretch` (the flexbox default) AND a
  percentage `max-height`/`height` is involved anywhere in the chain. Grep for
  `align-items:\s*(flex-start|center|flex-end)` combined with a percentage height/max-height
  on that container's children before assuming a `min-height: 0` pass alone will fix a
  "content grows unbounded" flexbox bug.
- When a scrollable flex container's own capping finally starts working but its content
  still doesn't visibly overflow/scroll (`scrollHeight === clientHeight` even though there's
  clearly more content than fits), check whether the DIRECT CHILDREN are themselves
  shrinking instead of the container clipping them — `flex-shrink: 0` on the repeated
  item/card/row component is the fix, not a further tweak to the container.

## Connections to Existing Knowledge

- `taskmanager-task-editor-overflow-667-pr14-merged-testing-trunk-is-main.md` and the
  in-code comment this task's own description cited (lines ~278-283 of `App.css`, the
  `.batch-overlay` comment) — that comment already flagged this exact `min-height: 0` +
  `overflow: hidden` pattern as solved once (task 667) and never mirrored elsewhere; this
  task is one of those unmirrored spots, but needed TWO more fixes beyond the pattern that
  comment describes, because `.lanes`'s `align-items: flex-start` and `.lane-cards`'
  card-list children are structurally different from `.task-editor-overlay`'s simpler
  single-scrollable-child case (no percentage-max-height-on-a-non-stretched-item, no
  many-shrinkable-children situation there).

## Actionable Takeaways

1. For any "make this flexbox column/panel scroll internally instead of growing" fix: after
   applying the standard `min-height: 0` chain + `overflow: hidden` on the panel + `flex: 1`
   on the scrollable body, ALWAYS live-measure (not just re-read the CSS) whether the panel's
   own height actually got capped. If it's still growing to content size, check the parent's
   `align-items` — anything but `stretch` combined with a percentage `max-height`/`height`
   on the panel silently defeats the whole fix.
2. Once the panel itself is capped and its `overflow-y: auto` is confirmed, ALSO check
   `scrollHeight` vs `clientHeight` on it directly — if they're equal despite obviously more
   content than fits, the repeated child component is shrinking instead of the container
   scrolling; add `flex-shrink: 0` to that child.
3. When seeding live test data via a REST API for a TaskManager/JengoWork score-gated
   swimlane, remember the "being created past backlog/needs input" gate from
   `VerifyGateService.CheckScores` — a POST to a `ready`/`inprogress`-kind lane 422s with
   `{"gate":"scores","missing":[...]}` unless `value`/`effort`/`intentConfidence` are all
   supplied in the same payload.
