---
title: Removing a render-gate condition can silently satisfy a same-day sibling PR's CSS fix
source: a client Insights, tasks 869ejc16r + 869ejc16t (2026-08-15)
type: pattern
date_integrated: 2026-08-15
tags: [css, adjacent-sibling-selector, wordpress, php-conditional-render, cross-task-dependency, a client-platform]
relevance_to_jengo: recurring class of bug in a client-platform's page-conditional footer/CTA rendering; the fix for one task can retroactively resolve (or reintroduce) a different open task's bug without either task's diff mentioning the other
---

# Removing a render-gate condition can silently satisfy a same-day sibling PR's CSS fix

## Core Claims
1. In `wordpress/theme/footer.php`, `$bi_footer_has_own_closing_cta` is a PHP conditional that
   suppresses the `.bi-reg-bar` section on certain page types (previously including
   `is_front_page()`), which changes what `.site-footer`'s *actual* preceding sibling is at
   runtime (either `.bi-reg-bar` or `.bi-bcc-sticky-section`, depending on the page).
2. Task 869ejc16t's PR #1070 added an adjacent-sibling CSS rule,
   `.bi-reg-bar + .site-footer { margin-top: 0; }`, to close an empty-band gap — but review
   caught that this rule silently does NOT apply on the homepage, because footer.php's gate
   swaps in `.bi-bcc-sticky-section` as the real sibling there instead.
3. Task 869ejc16r's PR #1069 (opened independently, same day) needed to drop
   `is_front_page()` from that exact same gate for an unrelated reason (removing a duplicate
   homepage CTA band left the homepage showing zero bands instead of one).
4. Once 869ejc16r's gate change lands, `.bi-reg-bar` becomes the homepage's real
   `.site-footer`-preceding sibling again — which means 869ejc16t's already-written CSS rule
   will now correctly apply on the homepage too, **without 869ejc16t's own diff changing at
   all**. Neither PR's diff, title, or description mentions the other.

## Key Concepts
- **Adjacent-sibling CSS selectors under conditional server-side rendering**: `A + B` in CSS
  is a claim about actual DOM adjacency at render time, not about the source code's visual
  proximity. When `A`'s presence is gated by a PHP conditional, the CSS rule's applicability
  silently depends on that conditional's current logic — a static read of the CSS can't tell
  you which pages it fires on; you have to trace the gate.
- **Textually non-conflicting, semantically coupled sibling PRs**: two same-day PRs can touch
  completely different files (one PHP conditional, one CSS rule) with zero git merge conflict,
  yet be functionally coupled such that PR A's outcome depends on PR B's state. `git diff`/`git
  merge` tooling cannot surface this; only tracing the actual gate condition and what sits on
  either side of the guarded section can.

## Implications for Jengo
- When reviewing or implementing ANY change to a PHP conditional that gates a section's
  presence (`is_front_page()`, `is_page_template()`, etc.), grep for CSS adjacent-sibling
  selectors (`+`) referencing the gated section's class — a gate change can silently fix OR
  silently break such a rule on whichever pages the gate's truth value just flipped for.
- When two same-day sibling tasks touch the same page/section (even via different files), post
  a short cross-reference comment on the OTHER task noting the dependency once you understand
  it — don't assume the other task's own reviewer will independently spot a same-day PR they
  have no textual link to. This was done here: a comment was posted on 869ejc16t from within
  869ejc16r's session, since 869ejc16r's own fix made 869ejc16t's fix retroactively correct.
- Before writing a NEW CSS rule to patch a missing adjacent-sibling case (the reviewer's
  fallback suggestion for 869ejc16t: also handle `.bi-bcc-sticky-section + .site-footer`),
  check whether an in-flight sibling PR is about to change which element is actually adjacent
  on the page in question — the "missing case" may resolve itself for free once both land,
  and adding CSS for it anyway just leaves stale unreachable-on-that-page-type rules around.

## Connections to Existing Knowledge
- [[review-conditional-render-swaps-adjacent-sibling-css-target-869ejc16t]] — the originating
  finding that a PHP conditional render swaps in a different CSS adjacent-sibling target on the
  homepage (this document is the follow-up: what happens once the conditional itself changes).
- Related to the "dual-render sync" and "opt-in-wiring-gap" pattern family documented across
  the a client-platform homepage review batch (2026-08-10) — another instance of a fix in one
  render path (here: a PHP gate) having consequences for a sibling render/style path (here: a
  CSS selector) that isn't visible from either diff alone.

## Actionable Takeaways
- Grep `+ .<selector>` CSS rules whenever changing a PHP presence-gate on the class the rule's
  left-hand side names.
- Cross-task dependency comments are cheap (one API call) and prevent a reviewer or future
  session from re-deriving the same connection from scratch, or worse, shipping redundant CSS.
