---
title: a client Insights "Century of Innovation" milestones — shared untranslated source function
source: ClickUp task 869em07u9 (a client Insights, refinement session)
type: pattern
date_integrated: 2026-08-19
tags: [a client-insights, i18n, wordpress, shared-component, single-source-of-truth]
relevance_to_jengo: reusable gotcha for any future a client Insights i18n refinement/implementation touching the About page or the Types archive page
---

## Finding

`bi_century_milestones()` (`wordpress/theme/functions.php:462-473`) is the single source of
truth for the 8 year/label pairs (`1909 Early Origins` … `2016 Modern Excellence`) rendered as
a horizontal timeline strip. It returns raw English strings with zero `bi_stm()` wrapping, and
is consumed untranslated by **two independent pages**:

1. `page-about.php:78` → `$bi_about_data['historyMilestones']`, which feeds BOTH the
   server-rendered loop at `page-about.php:121-126` AND the client-side React re-render at
   `AboutPage.tsx:49` (via the `bi-about-data` JSON script tag — the usual dual-render-owner
   pattern for this repo's "owned pages").
2. `archive-bcc_type.php:641` — the Types archive's own "Century of Innovation" section, which
   ALSO has its own untranslated eyebrow text (`"A century of innovation"`) and CTA link
   (`"Explore timeline →"`) at `archive-bcc_type.php:637-638`, unrelated to the milestone array
   itself but in the same untranslated section.

## Why this matters

A ticket scoped to only one of these two pages (869em07u9 asked only about the About page) can
be fixed either narrowly (wrap the labels at each call site) or at the source
(`bi_century_milestones()` itself) — fixing at the source translates both pages in one PR for
the same effort, since they already share the one function specifically to avoid date drift
(per the function's own docblock, written for task 869egbvqp). The refinement for 869em07u9
recommended fixing at the source and calling this out as a free side benefit, not a scope
expansion — the Types archive's own extra untranslated strings (eyebrow + CTA) still need a
separate, explicit fix if scoped in.

## How to apply

Before speccing or implementing any i18n ticket that touches either `page-about.php`'s
timeline/history section or `archive-bcc_type.php`'s "Century of Innovation" section, check
whether `bi_century_milestones()` has already been translated — a fix on one page does not
imply the other is also fixed unless the translation was done inside the shared function.

See also [[a client-i18n-followup-chain-shared-block-at-scope-boundary-869ek3x2t]] for the
general pattern (i18n fixes scoped to a named container missing an adjacent shared block) —
this is a concrete instance of that same family, one level up (a shared *function*, not just an
adjacent DOM block).
