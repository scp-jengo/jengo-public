---
title: Task-named "family member" conflated with a dead/unrelated component, missing the real live one
source: JengoWork task 3216 (a client Insights), PR #1409, review session 2026-09-10
type: discovery
date_integrated: 2026-09-10
tags: [code-review, a client-platform, css, dead-code, wordpress, react]
relevance_to_jengo: reusable review-checklist pattern for any "sweep every X sitewide" CSS/token-migration task
---

# Task-named "family member" conflated with a dead/unrelated component, missing the real live one

## Core Claims
1. When a task's own spec text names a specific component by an informal/historical name
   ("era-strip edges"), an implementer's own inventory/exclusion reasoning can misidentify
   which literal codebase artifact that name refers to — even while being internally
   consistent and well-documented.
2. The misidentified target can turn out to be genuinely dead code (zero live consumers
   anywhere: no PHP template, no JSX render, no JS selector) — meaning the misdiagnosis has
   zero visual/functional consequence on its own.
3. But the misdiagnosis is still a symptom: it means the implementer's search for "every
   component matching this pattern" stopped short, and a DIFFERENT, live, structurally
   identical component was never found or converted — a real, in-scope gap.

## Key Concepts
- **Dead-CSS component**: a full block of CSS (class + BEM-style sub-classes) with no
  markup generator anywhere in the codebase (PHP template, JSX/TSX component, or JS string
  builder). Detect with a repo-wide grep for the literal class name across every source
  file type (`.php`, `.tsx`, `.jsx`, `.js`) — a hit ONLY inside the `.css` file itself is
  the tell.
- **Structural sibling detection**: once a PR correctly converts one instance of a UI
  pattern (e.g. a "section title + border-bottom rule" divider, `.bi-masthead`), grep for
  OTHER selectors sharing the same shape (border-bottom on a heading-adjacent wrapper,
  same gold-alpha look-alike color) — the PR having already recognized and fixed the
  pattern once is strong evidence it *should* have caught every instance, making a missed
  structural sibling a stronger finding than an isolated missed rule would be.

## Key Relations
- Task prose naming a component informally (X) → codebase may have BOTH a dead component
  literally named X AND a live, differently-named component that is what X actually
  referred to in practice (naming drift over the project's history, evidenced here by an
  old code comment referring to the hero timeline as "the era strip").
- A PR's own "why we excluded Y" table entry citing "Y = Z" (an identification claim) is
  exactly as verifiable/falsifiable as a root-cause claim — grep for Z's real markup
  consumers before accepting the equation.

## Architecture / Mechanism
a client-platform (WordPress theme + React soft-nav SPA) has several UI eras layered on top
of each other in `main.css` — versioned component blocks (`v0.3.1 — ERA STRIP`) that were
superseded by later redesigns (`.bi-era-ribbon`, `.bi-era-header`/`TypeGrid.tsx`) without
ever being deleted. `grep -rln "<class>" --include=*.php --include=*.tsx --include=*.jsx .`
across the whole repo (theme + `wordpress/react-frontend`) is the cheap, definitive check
for "is this CSS block still reachable" — cheaper than trying to reason about it from CSS
alone.

## Implications for Jengo
For any "sweep every instance of pattern X sitewide" task (hairline widths, letter-spacing
tokens, color tokens — this whole review prompt already documents ~8 of these), when the
task text names a component informally:
1. Grep the literal name as a CSS class first — if it exists, verify it's LIVE (repo-wide
   grep across PHP/JSX/JS, not just CSS) before trusting it's "the" target.
2. Independently grep for OTHER selectors sharing the exact structural pattern the PR
   already fixed elsewhere (same "heading + border-bottom" shape, same excluded-color
   palette) — a PR's own successful pattern-recognition on one instance is the strongest
   evidence for what to check next, stronger than the task's own named examples.
3. Dead code and a missed live sibling are two SEPARATE findings — don't let a correct
   observation about dead code ("no action needed there") substitute for closing the loop
   on why the search stopped there instead of continuing to a live sibling.

## Connections to Existing Knowledge
- Sibling pattern in the same review-prompt family: `DEAD-RESOURCE-SINK CHECK` (an ability
  effect with no consumer) and `TASK-NAMED-TOUCHPOINT-IS-ORPHANED-ENDPOINT CHECK` (a task
  names a validation site that turns out unreachable) — both are "the thing the task named
  isn't what actually matters" patterns; this one adds the twist that the named thing being
  dead is a genuine, correct observation that nonetheless masks a real miss elsewhere.
- `css-central-token-migration-leaves-inherited-and-hardcoded-leftovers-869etqyny.md` and
  `a client-insights-hairline-family-refinement-scope-audit-3216.md` (this task's own prior
  refinement notes) — same "sitewide sweep" task class.

## Actionable Takeaways
When reviewing a "convert every instance of design-token pattern X" PR that includes an
inventory/exclusion table: don't just check each listed item is correctly categorized —
independently re-derive the search (grep for the structural shape of an already-confirmed
in-scope selector) and check whether the inventory's own exclusion reasoning for a
task-named example is actually correct before trusting the search was exhaustive.
