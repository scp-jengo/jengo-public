---
title: JS translation dictionary keyed by full locale code silently overwrites correct server-rendered i18n text on key mismatch
source: task 869em7r8w (a client Insights, ClickUp refinement)
type: pattern
date_integrated: 2026-08-19
tags: [a client-insights, i18n, wordpress, javascript, locale-fallback, silent-failure]
relevance_to_jengo: extends the existing "shared untranslated source" and "document_title_parts" i18n pattern family with a new failure mode -- client JS can clobber correct server-side i18n after the fact
---

## The pattern

`wordpress/theme/inc/bi-tour-i18n.php`'s `bi_tour_translations()` keys its Chinese
translations as `'zh-CN'`. The site's actual locale code, set via
`stm_get_current_language()` and printed as `<html lang="...">` by
`bi_html_lang_attributes()` (`functions.php:55`), is the plain 2-letter STM code
`'zh'`. `assets/js/tour.js`'s `getLang()` does an exact match against
`document.documentElement.lang`, then a hyphen-split fallback (`raw.split('-')[0]`)
-- neither direction bridges `'zh'` to `'zh-CN'`, so it silently resolves to the
`'en'` default.

The interesting part isn't the missed key -- it's the blast radius. `tour.js`'s
`initTriggers()` runs on every page load and does this to every
`[data-bi-tour-trigger]` element:

```js
var label = tour.copy.trigger || 'Take the tour';
el.setAttribute('aria-label', label);
el.setAttribute('title', label);
if (el.classList.contains('site-footer__tour-trigger')) el.textContent = label;
```

`footer.php` had ALREADY correctly server-rendered the Chinese string via
`bi_stm('footer.tour', 'Take the tour')` (which does have a working `zh` key in
`inc/bi-chrome-i18n.php`). `initTriggers()` overwrites that correct text with the
wrong English fallback a moment after page load, client-side, with zero error
anywhere. Arabic was unaffected only because its key (`'ar'`) happens to match the
locale code exactly -- there is nothing about the AR path that is more "correct",
it just never exercises the bug.

## Why this generalizes

Any JS module on this site that keeps its own translation dictionary (keyed by
its own guess at locale format) is a second, independently-drifting i18n source
next to the STM-backed `bi_stm()` PHP mechanism -- and unlike a merely-untranslated
string, a mismatch here can regress a string that PHP already got right. Grep for
other `wp_localize_script(...)`-fed translation objects with hardcoded locale keys
before assuming a `bi_stm()` fix is sufficient for anything with a JS-side runtime
component (tour, live chat widgets, any client-rendered overlay).

## Reuse

Before trusting a "correctly localized" server-render for any component with
JS behavior attached, check whether a JS module also touches the same DOM node
post-load. A curl/view-source check of the initial HTML is not sufficient evidence
if client JS can still mutate it afterward.

## Update (2026-08-20, implementation session, PR #1151)

The investigation comment cited the breadcrumb's raw-`$primary_cat->name` gap at
two specific line numbers (`single-bcc_type.php:636` and `:851`). Grepping the
whole file for every `$primary_cat->name` occurrence turned up a third,
uncited usage feeding `siblingTypes.categoryName` (~line 800, the "More from
this category" section's client-data JSON) with the exact same untranslated
bug. A line-number-scoped root-cause citation in an investigation comment is a
pointer to where the bug was *found*, not a guarantee of every place the same
raw field is used — grep the whole file for the cited variable/field before
treating the citation list as exhaustive.
