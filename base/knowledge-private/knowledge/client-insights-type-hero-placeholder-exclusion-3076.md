---
title: A Done-when list's silent omission of an "obviously similar" surface can be deliberate
source: task 3076 (a client Insights, era-matched photo placeholder cascade)
type: pattern
date_integrated: 2026-09-10
tags: [a client-platform, scope-discipline, code-comments, done-when]
relevance_to_jengo: any task that says "apply X everywhere Y currently happens" — check every candidate surface for a recent, explicit, contrary decision before extending scope to one the task's own Done-when list doesn't name
---

# A Done-when list's silent omission of an "obviously similar" surface can be deliberate

## Core Claims

1. When a task lists several specific surfaces that should get a UI change
   ("category hero, subcategory cards, gallery, type cards, homepage tiles")
   and does NOT list an otherwise-obvious sibling surface (here: the type's
   own detail-page hero, which shares the exact same `bdb-cat-hero` markup
   pattern as the category hero that IS listed), the omission can be a
   deliberate scope boundary, not an oversight to "fix" by extending
   consistency.
2. The strongest confirming signal is a recent, explicit, name-and-date
   code comment recording the product owner's own decision for that exact
   surface — here, `single-bcc_type.php` carried "Task 3046 (the owner
   09-09): no Wikimedia stock, no era/heritage placeholder — a type
   without real photos renders its hero on the plain backdrop and shows no
   borrowed imagery," dated the same day as the task doing the broader
   rollout.
3. A narrower, more general comment for a DIFFERENT-but-similar surface
   (the category hero's own comment said only "no Wikimedia fallback",
   without the stronger "no era/heritage placeholder" clause) is not the
   same commitment — don't let a near-duplicate comment on a sibling
   surface launder the stronger, more specific one into "obviously stale
   now".

## Architecture / Mechanism

`single-bcc_type.php`'s hero (`$ambient`) and `taxonomy-bcc_category.php`'s
hero (`$cat_hero_img`) both render through the identical `bdb-cat-hero`
markup/CSS, making them look like one "hero pattern" that should always be
kept in sync. They are not: task 3076's Done-when list named the category
hero explicitly for the branded-placeholder swap and never mentioned the
type hero at all, which lines up exactly with the type hero's own stronger,
more recent code comment. Extending the fix to the type hero anyway would
have both violated an explicit recent decision and gone beyond what the
task actually asked for.

## Implications for Jengo

- Before broadening a "make X consistent everywhere" fix to a surface the
  task doesn't name, grep that surface's own code for a comment recording a
  deliberate decision (names, dates, "task NNNN" citations are the
  strongest signal) — treat a hit as a hard boundary, not a stale
  leftover to clean up.
- A task's Done-when bullet list is itself evidence: if it enumerates
  several surfaces precisely and skips one that would be trivial to include
  by copy-paste, that's more likely deliberate than an oversight,
  especially when independently corroborated by a code comment.
- Two similar-sounding comments on sibling surfaces are not
  interchangeable — compare their literal wording (a narrower "no X
  fallback" is not the same commitment as a broader "no X, and no Y
  either") before treating one as evidence the other is outdated.

## Actionable Takeaways

- When implementing a sitewide UI-consistency task, audit every candidate
  surface's existing code comments for contrary, dated decisions BEFORE
  writing the diff, not just before finalizing it — this is cheap (one
  grep per surface) and prevents silently overturning a recent, explicit
  product call.
