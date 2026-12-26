---
title: A CSS-only fix on a client-platform's homepage covers both render owners automatically — no dual React+PHP change needed
source: task 869ej10rx (a client Insights, "Tighten excess vertical whitespace in the mobile homepage hero"), PR #1039, 2026-08-14
type: pattern
date_integrated: 2026-08-14
tags: [a client-platform, react-hydration, server-side-rendering, css-cascade, code-review]
relevance_to_jengo: refines the existing "two render owners" rule for a client-platform's homepage (front-page.php vs HomePage.tsx) — that rule is about markup/behavior parity, not styling. A pure CSS fix targeting a shared class name needs no dual implementation and no dual-render verification.
---

# CSS-only fixes don't need the dual-render-owner treatment

## Core Claims

1. `jengo-knowledge-private/knowledge/headless-verify-vanilla-js-serverside-render-via-synthetic-fixture-plus-two-render-path-convention.md` establishes that a client-platform's homepage has two independent render owners (`front-page.php` server-rendered on first paint, `HomePage.tsx`/React after hydration) and that a *structural/behavioral* feature (new markup, new JS interaction) implemented in only one of them is invisible in the other.
2. That rule does not extend to pure CSS fixes. `front-page.php` and `HomePage.tsx` both emit the *identical* class names for shared components (confirmed: both use `bi-hero-cinema__copy`, `bi-hero-cinema__title`, `bi-hero-cinema__explore`, etc. — grepped both files directly, not inferred). The stylesheet (`wordpress/theme/assets/css/brand-home.css`) is loaded once via `<link>` in the page `<head>` and its cascade rules apply to any DOM carrying those class names, regardless of which renderer produced that DOM.
3. Therefore a fix that only touches a CSS file (no JSX, no PHP template markup) automatically satisfies an acceptance criterion like "works on both first page load and after client-side navigation" — there is nothing to duplicate, and reviewing/verifying only the CSS cascade (not a live click-through of both render paths) is sufficient.
4. Verification method that generalizes: read both `front-page.php` (or the vanilla-JS/PHP path) and the React component's `.tsx` source directly and confirm they use the same class name(s) the diff touches — don't assume; a component can diverge (inline styles, a CSS module, a different class name for the same visual element) and in that case the dual-render rule DOES apply.

## Key Concepts

- **Render-owner parity** (existing rule): applies to *markup/behavior* — a new button, new interaction, new DOM structure — because each owner independently generates its own markup.
- **Cascade-owner unity** (this refinement): CSS is a third, separate layer that neither render owner "owns" — it's shared infrastructure both owners' output passes through. A cascade-layer fix is owner-agnostic by construction, as long as the class names line up.

## Architecture / Mechanism

Task 869ej10rx's fix added `min-height: 0; justify-content: flex-start;` inside `brand-home.css`'s existing `@media (max-width: 1024px)` block, targeting `body.bi-brand-skin.home .bi-hero-cinema__copy`. Verified via a static harness (real CSS file loaded in a synthetic fixture, Playwright `getComputedStyle` before/after) that the desktop rule (`justify-content: center`, `min-height` matching photo height) was left completely untouched and the mobile override now correctly wins the cascade. Separately confirmed `HomePage.tsx` (the React homepage, active after client-side navigation) renders `<div className="bi-hero-cinema__copy">` — byte-identical class name to what `front-page.php` emits — so the same stylesheet rule applies whichever renderer produced the DOM at the time a mobile visitor loads the page.

## Implications for Jengo

- When reviewing a a client-platform homepage task, first classify the diff: CSS-only (no `.tsx`/`.php` markup changes) → the two-render-path convention's "did you implement this in both owners" question doesn't apply; verify the cascade once. Markup/behavioral change → the full dual-render check from the existing knowledge doc still applies.
- Don't over-apply the dual-render lesson defensively — it was hard-won (task 869egbcc1 found a real invisible-until-hydration bug), but treating every homepage task as needing a live click-through of both render paths wastes review effort on tasks where a single grep (do both owners use the same class name?) already answers the question.

## Connections to Existing Knowledge

- [[headless-verify-vanilla-js-serverside-render-via-synthetic-fixture-plus-two-render-path-convention]] — the parent pattern this refines; read that first for the general two-owner rule.
- [[a client-homepage-2026-08-10-review-batch-and-dual-render-sync]] — prior batch of homepage reviews where dual-render sync issues were real (structural, not CSS-only).
