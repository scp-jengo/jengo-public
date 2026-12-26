---
title: Removing a homepage section can leave a dead body.home CSS override coupled to it
source: a client Insights task 869egbckn (a client-platform, PR #902)
type: pattern
date_integrated: 2026-08-10
tags: [css, refactoring, a client-platform, dead-code, verification]
relevance_to_jengo: recurring homepage-consolidation work on a client-platform (2026-08-10
  review batch) repeatedly moves or removes sections from front-page.php; each removal risks
  leaving a stale visual-coupling rule behind with no functional signal that it's now wrong
---

# Removing a homepage section can leave a dead body.home CSS override coupled to it

## Core Claims

1. A page-scoped CSS override (`body.{page} .some-shared-class { ... }`) can exist purely to
   blend a page-specific section with an adjacent generic one (e.g. zero the shared element's
   top margin because the previous section is full-bleed and needs to butt up against it).
2. Removing the page-specific section does not break the build, does not throw a lint/type
   error, and does not fail any existing test — the override rule is syntactically valid CSS
   applying to a class that still exists. The coupling is purely visual/contextual, invisible
   to every mechanical check available in this repo (`php -l`, `tsc --noEmit`, brace-balance).
3. Left in place, the override now applies unconditionally to a section that no longer has the
   neighbor it was written for — silently changing that section's default spacing/background/
   border everywhere the override's selector still matches (here: on every homepage load).

## Key Concepts

- **Coupled override**: a CSS rule scoped to page/context X that assumes a *specific other*
  element's presence/position, not just its own class.
- **Silent staleness**: the rule doesn't reference the removed element by name (it targets a
  shared class like `.site-footer`), so grepping for the removed element's own class names
  after deletion won't surface it.

## Architecture / Mechanism

On a client-platform, `front-page.php` had a full-bleed closing photo section
(`.bi-closing-full`) as the last element before `get_footer()`. A homepage-only override family
existed:
```css
body.home .site-footer {
  margin-top: 0;                 /* close the gap so the footer visually
                                     continues the full-bleed photo above */
  background: linear-gradient(...);/* dark gradient meant to blend with the photo */
  border-top: ...; box-shadow: ...;
}
```
Task 869egbckn moved that section's content (tagline + CTA buttons) into a new site-wide footer
band. The closing section's markup was deleted from `front-page.php`/`HomePage.tsx`. The
`body.home .site-footer` override family was easy to miss on a first pass — it doesn't mention
`.bi-closing-full` anywhere, and nothing about deleting `.bi-closing-full` looks incomplete
without deliberately asking "does anything ELSE assume this section's continued existence?"

## Implications for Jengo

When a task removes or relocates a section from a page template (not just edits its own
content), the removal checklist is not "delete the markup + delete this section's own CSS
block" — it's:
1. Delete the section's own markup + its own-scoped CSS (`.section-class`, `.section-class__*`).
2. Grep for the surrounding page-scope selector pattern (`body.{page-slug} .{neighbor-class}`
   in this codebase's convention, but the general shape is "a same-file/same-stylesheet rule
   whose selector names a DIFFERENT element than the one being removed") — these are the
   coupled overrides a removal can strand.
3. For each hit, read the rule's own comment (this codebase consistently documents *why* a
   page-scoped override exists) — if the stated reason is "so it blends with `<removed
   section>`", the rule's premise is now false and it should be removed too, not left dormant.
4. Re-verify the now-orphaned neighbor's default (non-overridden) appearance is what the DoD
   actually wants — often, as here, the answer is "yes, identical treatment on every page is
   the whole point of the task", which makes deleting the override the *correct* fix, not
   just cleanup.

## Connections to Existing Knowledge

- [[a client-homepage-2026-08-10-review-batch-and-dual-render-sync]] — same batch of homepage
  consolidation tickets; several other tasks in this batch move/remove sections and should
  apply the same coupled-override check.
- [[a client-footer-stats-869egbch0-pr891-opened]] (private memory) — sibling PR also editing
  `footer.php`, unmerged at the time this PR was opened; flagged for reviewer de-duplication
  rather than silently overlapping.

## Actionable Takeaways

- After deleting a section, run `grep -n "body\.{page-class}\|{removed-section-class}"` across
  the stylesheet, not just the removed class's own name — the coupling rule references the
  *neighbor*, not the removed thing.
- Trust in-repo CSS comments that explain *why* an override exists; they're often the fastest
  way to confirm a rule's premise just became false.
- A real browser render (Playwright against a stub-WP harness executing the actual PHP
  template, real compiled CSS) catches this class of staleness empirically — screenshot the
  page the removal touched, not just the isolated section that changed.
