---
title: a client-platform sitewide CSS token-unification follow-up - refinement-stage scope audit, not just verification-stage
task: 3216 (a client Insights, JengoWork board 2, refinement session)
date: 2026-09-11
---

## Pattern

A "make this design property consistent sitewide" follow-up task (here: unify all
divider-hairline thickness to the value a prior task already set on one element) needs
the same false-positive-scope audit at REFINEMENT time that similar tasks have needed
at VERIFICATION time (see `a client-brand-skin-scoped-override-plus-cascade-verify-869etqypm.md`
and `css-central-token-migration-leaves-inherited-and-hardcoded-leftovers-869etqyny.md`,
both from implementation/review sessions). Doing this audit during refinement, before
value/effort are estimated, matters because a naive read of the task text ("apply the
token everywhere this pattern appears") massively overstates or understates the real
surface depending on which grep you run first.

## Concrete instance

Task 3216 asked to introduce a hairline-WIDTH token (2px) next to the existing `--line`
COLOR token and apply it to "the decorative separator/hairline family" sitewide, citing
"the search-box lines under the hero" as one example. Two things only a real grep-and-read
pass surfaced, neither obvious from the task text alone:

1. **The element the human named by description doesn't use the base token at all.**
   `.bi-home-search`'s border (main.css) is `hsl(var(--gold-hsl)/.12)` - a completely
   different color+opacity system from `var(--line)`. A spec that only asked for a width
   bump on that selector would have shipped a border that's still the wrong color and
   still doesn't visually match the hero. The fix needs a color change AND a width change,
   not just the property the task title mentions.

2. **The "grep for the color token" surface is 15 real candidates; the "grep for the
   general 1px-border pattern" surface is 200+, almost all out of scope.** `var(--line)`
   itself only appears ~13 times across the CSS. But the family the owner actually described
   (any thin divider/separator line, not just ones already on the newer token) also
   plausibly includes the much larger set of legacy `hsl(var(--gold-hsl)/.XX)` 1px borders
   main.css uses for cards, badges, table rows, and chat panels - and the task's own
   explicit exclusions (button outlines, table cell borders, focus rings, card borders)
   only rule out MOST of those, not all: a divider line INSIDE a card (between a photo and
   its caption) can be in-family even though that same card's own 4-side outer border is
   explicitly excluded. This is a real judgment call embedded in nearly every candidate,
   not a one-time fork.

## Why this matters for the refinement stage specifically

Effort estimation and the "does this need needs-input" call both depend on knowing which
of these two readings is closer to true. Guessing wrong in either direction either grossly
underestimates the ticket (treating it as a ~3-selector fix when it's really a sitewide
audit against a 12,000-line stylesheet) or wrongly routes it to `needs input` for a
the owner decision that the task's own stated exclusion criteria (separator vs. card/button/
table/focus-ring) already answers well enough for an implementer to execute, self-correcting
via the PR's own required inventory list.

## Reusable check

For any "unify/apply token X everywhere pattern Y appears" refinement task:
1. Grep for the CURRENT token/value the fix is supposed to standardize TO (narrow, gives
   real known-good candidates).
2. Separately grep for the general CSS PROPERTY/PATTERN the task describes in prose
   (usually far wider - surfaces both the true remaining scope and the out-of-scope noise
   the task's own exclusion list has to be checked against).
3. Check whether every element the human named BY DESCRIPTION in the ticket is actually
   using the token being standardized - if not, the fix is bigger than "change one number."
4. Write the Done-when/Technical notes around named candidates plus the exclusion logic,
   not a bare "sweep the codebase" instruction - let the PR's own required inventory list
   (already part of this task's Done-when) be the safeguard for the judgment calls, rather
   than pre-resolving all of them in the spec or bouncing to needs-input for a decision the
   stated exclusion rule already answers.
