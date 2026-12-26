---
title: Scoped CSS regression fix left a shared button class exposed to the same bug again
source: ClickUp task 869ekj972 (a client Insights, refinement session)
type: pattern
date_integrated: 2026-08-18
tags: [css, cascade-specificity, a client-insights, wordpress, regression-debt]
relevance_to_jengo: recurring failure mode in a client-platform's brand-home.css; generalizes to any codebase reusing a shared component class across multiple wrapper contexts
---

# Scoped CSS regression fix left a shared button class exposed to the same bug again

## Core Claims

1. `brand-home.css` has two same-specificity rules on the shared class `.bi-curated-closing__actions a`: an early solid-gold base rule, and a later transparent/outline override that wins the cascade by load order.
2. A prior regression (commit "Fix reg-bar primary button regression") fixed this by adding a THIRD rule scoped to one specific wrapper (`.bi-reg-bar .bi-curated-closing__actions a:not(.is-secondary)`), restoring solid gold — but only inside that one wrapper.
3. When the same shared button markup (`.bi-curated-closing__actions a`) was reused in a new wrapper (`.site-footer__cta-actions`, added later for a site-wide footer CTA band), it fell straight back into the outline-style bug — the earlier fix never generalized to the shared class, only patched the one instance that had been reported.
4. Reported as "the left button on the homepage doesn't have the right style" — but the affected component is a site-wide `footer.php` element, not a homepage-specific one. The homepage just happens to be the page the reporter was looking at when they noticed the (footer-wide) bug.

## Key Concepts

- **Scoped-fix debt**: fixing a cascade bug by adding a more-specific selector scoped to the reported instance, instead of fixing the shared class the instance draws from. Silences the symptom without removing the underlying same-specificity conflict — any other consumer of the shared class remains exposed and will reproduce the identical bug the next time someone reuses that markup.
- **Same-specificity load-order win**: two selectors of equal specificity resolve by source order in the cascade, not by "which one looks more correct." A later unrelated rule anywhere in the same file can silently override an earlier, semantically-primary rule for every element matching both.

## Architecture / Mechanism

`brand-home.css`: solid-gold base rule on `.bi-curated-closing__actions a` (early in file) → later same-specificity outline rule targeting the same selector (also matches `.bi-editorial-cta__link`, so it wasn't written with this shared button in mind) → scoped override restoring gold, but keyed to `.bi-reg-bar` ancestor only. Any new wrapper around `.bi-curated-closing__actions a` inherits the outline style by default and needs its own copy of the scoped override to look right — an easy step to skip since nothing fails loudly (no build error, no test breaks — this repo has no visual-regression suite).

## Implications for Jengo

- When investigating "one instance styled correctly, a similar-looking instance styled wrong" bugs in this codebase (or any CSS codebase with a similar shared-component-class pattern), check for exactly this shape: a working instance's ancestor-scoped override rule vs. a newer instance's wrapper class that was never added to that override's selector list.
- The durable fix is to generalize the override to the shared class itself (`.bi-curated-closing__actions a:not(.is-secondary)` site-wide) rather than adding yet another wrapper-scoped copy — otherwise a third reuse of this button markup reproduces the same bug a third time.
- A bug report naming "the homepage" doesn't guarantee the affected component is homepage-specific — check whether it's a shared template partial (header/footer) rendered on every page before scoping a fix or a ticket to "homepage only."

## Connections to Existing Knowledge

- Related but distinct from `css-attribute-selector-specificity-beats-class-manual-screenshot-catch-404.md` (element+attribute selector beating a class selector) — this case is same-specificity + load order, not a specificity mismatch.
- Related to the a client "two render owners" pattern (`front-page.php` vs `HomePage.tsx`) documented across several prior sessions — this ticket confirmed that pattern does NOT universally apply: `footer.php` is a single PHP-only render owner with no React counterpart, since the footer CTA band was deliberately moved out of both homepage templates on 2026-08-15 (ticket 869ejc16r) to stop duplication. Don't assume every homepage-visible element needs a matching React fix.

## Actionable Takeaways

- When refining/reviewing a future a client Insights CSS ticket, check `brand-home.css` for this exact cascade shape (base rule → later same-specificity override → wrapper-scoped restore) before assuming a fix needs new selectors from scratch — the working reference implementation is usually already in the file.
- Recommend the eventual fix generalize the `.bi-reg-bar`-scoped restore rule to cover the shared class broadly, closing the gap for any future third reuse.
