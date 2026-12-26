---
title: Sticky header vs sticky frozen-column z-index ordering — corner cell dominance means their relative order to each other doesn't matter
source: task 3670 (JengoWork board 3, iam-system), 2026-09-19
type: review-technique
date_integrated: 2026-09-20
tags: [css, sticky, z-index, review-false-positive, playwright-verification, iam-system]
relevance_to_jengo: prevents a false CHANGES-REQUESTED verdict on frozen-pane (spreadsheet-style) sticky table implementations
---

# Sticky header/column z-index: naive numeric comparison gives a false positive

## Core Claims

1. A classic "freeze header row + freeze first column" table (`position: sticky` on both
   the header `<th>`s and the first-column `<td>`s, plus a `sticky top-0 left-0` corner
   cell with the highest z-index) does NOT need the header row's z-index to be higher
   than the frozen column's z-index, even though that's the intuitive assumption ("header
   must render above content scrolling underneath it, including the frozen column").

2. PR #118 (owner/iam-system, task 3670) shipped: corner `z-30`, frozen username
   column `z-20`, header row (non-corner cells) `z-10`. On first read this looks backwards
   — the column has a HIGHER z-index than the header it's supposed to scroll underneath.

3. Careful geometric tracing (confirmed with an isolated Playwright harness reproducing
   the exact Tailwind classes) shows this ordering is correct:
   - The frozen column only ever exists in the x-range of its own width (e.g. 0–220px).
   - The header's non-corner cells only exist in the x-range to the right of that (>220px).
   - These two never spatially overlap **except** at the corner rectangle itself (x:
     0–220px, y: 0–headerHeight) — and that exact rectangle is where the CORNER cell
     lives, which has the highest z-index (30) and therefore always wins regardless of
     how header(10) and column(20) compare to each other.
   - Everywhere else, each sticky element only ever competes against ordinary
     non-positioned body/header cells (z-index: auto), and a positioned element with any
     positive z-index always wins against a non-positioned one — so 10 vs auto and 20 vs
     auto both resolve correctly independent of the 10-vs-20 relationship.
   - Net effect: the relative z-index ordering between "header row" and "frozen column"
     is **irrelevant** as long as the corner's z-index is the maximum of the three. There
     is no correct or incorrect ordering between them — both 10<20 and 20<10 work.

4. Verified empirically, not just reasoned about: built a standalone HTML file with the
   PR's exact class names (Tailwind CDN), rendered 60 rows × 12 columns, scrolled both
   directions simultaneously via Playwright, and checked `document.elementsFromPoint()`
   z-stacks at the corner and at header/column boundary points, plus visual screenshots.
   Zero bleed-through in any configuration — confirming the "looks backwards" ordering
   ships a fully correct frozen pane.

## Why this matters for review

A reviewer pattern-matching purely on "the task's own review notes say the corner needs
a HIGHER z-index than plain header/body cells" combined with "column(20) > header(10)
looks wrong" would flag this as CHANGES REQUESTED — a false positive that sends working,
correctly-tested code back to `todo` for no reason. The task's own "How to review" text
was actually narrower than my first-pass intuition suggested: it only required corner >
header/body, not header > column. Re-deriving the real geometry (which x/y ranges each
sticky element actually occupies, and where they can possibly overlap on-screen) before
concluding "the numbers are in the wrong order" would have saved the isolated-harness
detour — but building the harness was cheap (~5 min) and gave a definitive answer instead
of a guess, which is the right tradeoff when the reasoning is this easy to get backwards.

## Reusable technique

For any future review of a `position: sticky` frozen-pane/frozen-header implementation
where the z-index ordering looks suspicious: don't trust a numeric gut-check. Build a
minimal static HTML file using the Tailwind CDN (`<script src="https://cdn.tailwindcss.com">`)
with the *exact* class strings from the diff, enough rows/columns to require scroll in
both directions, then drive it with Playwright: `wrap.scrollTop`/`scrollLeft` to a
mid-transition position, `document.elementsFromPoint(x, y)` at the corner and at
header/column boundary coordinates to read the real paint order, plus a screenshot for a
human-readable sanity check. This isolates the CSS question from the app's auth/API
surface entirely and takes only a few minutes.

## Connections
- None yet in this knowledge base for sticky/frozen-pane CSS specifically — first entry
  of this kind. Link future frozen-table review findings here.
