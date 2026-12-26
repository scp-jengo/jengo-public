---
name: a client-shared-css-class-not-shared-content-mechanism-3266
description: on a client-platform, grepping for a shared CSS class (e.g. .bdb-cat-hero__desc) to find every element that needs an i18n/bidi fix over-scopes -- the class is reused by pages with entirely different content-generation mechanisms (curated/static vs. whole-field-translation-with-English-fallback), and only the latter is exposed to this bug class
metadata:
  type: project
---

Task 3266 (a client Insights, PR #1471, review session 2026-09-12): the fix
scoped bidi-direction handling for untranslated Latin text to the Type and
Category page hero descriptions (`.bdb-cat-hero__desc`), per the task's own
explicit Done-when. A repo-wide grep for that CSS class turned up FIVE other
consumers on `develop` before this PR ever touched anything:
`AboutPage.tsx`, `BccPage.tsx`, `CollectionPage.tsx`, `ContactPage.tsx`,
`SearchPage.tsx` -- all render a paragraph with the identical class name.

The instinct from the sibling knowledge note
(`css-unicode-bidi-isolate-alone-does-not-fix-rtl-punctuation-3134.md`'s
2026-09-11 addendum) is: "when a bidi bug is reported again after a prior fix
shipped for a different selector, grep for `unicode-bidi`/`<bdi>` coverage
first -- a sibling element rendering translated free-text through a separate
code path is more likely than a regression." That instinct is correct for
finding UNFIXED siblings of the SAME content mechanism. It does not
generalize to "every element sharing this CSS class needs the same fix."

**What actually determines exposure to this bug class is the CONTENT
mechanism, not the CSS class:** Type/Category descriptions come from
`bi_get_type_content_translation()`/`bi_get_term_translation()` -- a
whole-field translation layer that falls back to the raw English source when
no Arabic translation exists yet. That fallback is exactly what produces a
pure-Latin paragraph inheriting an `rtl` base direction. The five other
consumers of `.bdb-cat-hero__desc` render curated/static content instead:
`BccPage.tsx` pulls from a per-string STM key (`stm('rf.bcc.hero_subtitle',
...)` -- individually translated, no whole-field fallback);
`AboutPage.tsx`/`ContactPage.tsx`/`SearchPage.tsx` render `data.heroIntro`/
`data.heroDesc`/`data.heroIntro` -- static admin-authored copy, not a
translation-with-fallback field; `CollectionPage.tsx` renders `data.intro`
via `dangerouslySetInnerHTML` -- also not the same mechanism. None of these
is structurally capable of producing the specific "no Arabic translation
exists yet, so raw English renders as a whole rtl-based paragraph" state that
the Type/Category page is exposed to.

**How to apply:** before treating a shared CSS class as evidence of shared
bug exposure, trace each consumer BACK to its content source. Two elements
sharing a class name only share exposure to a content-shape bug (bidi
direction, missing-translation fallback rendering, XSS via
`dangerouslySetInnerHTML`, etc.) if they also share the mechanism that
produces the vulnerable content shape. A grep for the CSS class answers "who
else renders in this visual slot" -- it does not answer "who else can receive
the same kind of bad content." Do the second check by reading each
consumer's actual data source before recommending (or reviewing a claim
that limits scope to) a specific set of files.

This is a genuine question worth asking during REFINEMENT for a bidi/i18n
task too (not just review): a refiner who greps for `.bdb-cat-hero__desc` and
assumes all 7 consumers are in scope would over-broaden the task; a refiner
who reads only the task's own two named files without checking whether
OTHER already-existing consumers of the same content mechanism exist (e.g. a
future third page also fed by `bi_get_type_content_translation()`) would
under-scope it. Both directions need the content-mechanism trace, not the
CSS-class grep, to resolve.
