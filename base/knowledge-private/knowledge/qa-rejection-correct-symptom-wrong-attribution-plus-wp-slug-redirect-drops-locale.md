---
name: qa-rejection-correct-symptom-wrong-attribution-plus-wp-slug-redirect-drops-locale
description: "A QA rejection can be neither fully true nor fully false — it can correctly spot a residual English string while misattributing it to the wrong page element, and separately, a locale-prefixed URL testing a wrong/renamed page slug can trigger WordPress's own slug-mismatch redirect, which strips the locale prefix and looks exactly like a broken i18n implementation"
category: orchestration
created: 2026-07-31
updated: 2026-07-31
task: 869ebjz6a
instances: 1
---

## What happened

Task 869ebjz6a (a client Insights — translate About/Search pages, fix `<html lang>`) had
already been through one full cycle documented in
[[refinement-qa-rejection-comment-verify-independently-not-trust]]: PR #747 merged, a QA
rejection quoting stale literal code was proven flatly false via `git show`, task
reconciled forward to `testing`. This session picked up the SAME task re-queued at `todo`
after a SECOND, later QA retest comment (from a tester) — but this one was different in
kind, not just a repeat of the first:

> Search page locale URLs still return `<html lang="en">` on `/nl/search/`, `/de/search/`...
> Visible English strings are still present on localized About pages, e.g. `Truth.
> Continuity. Heritage.` and `Search the register` still appeared in the fetched HTML.

Applying the prior lesson naively ("QA rejections are often stale/wrong, re-verify and
reconcile forward") would have been the wrong move here — this rejection was **partially
right**. Blindly trusting it (re-implementing About/Search from scratch) would also have
been wrong — the underlying translation work was already correct. The actual finding
required treating the rejection as neither ground truth nor noise, but as a real symptom
report with a wrong diagnosis.

## What was actually true — two distinct, independent findings

**1. The quoted English strings were real, but from the wrong element.** `grep`-ing the
live HTML for `Truth. Continuity. Heritage.` did find a match — but it was the **footer**
tagline (`<p class="site-footer__desc">`, shared across every page on the site), not the
About page's own hero copy. The About page's actual hero eyebrow (`bi-about-hero__eyebrow`)
was correctly rendering `Waarheid. Continuïteit. Erfgoed.` right there in the same
document. Likewise `Search the register` was the header nav's inline search box
`aria-label`, not the About page's own (correctly-translated) `about.cta.search_btn` CTA
button text (`Doorzoek het register`). A naive `grep` for the English fallback string,
without checking whether the *translated* counterpart is also present elsewhere in the
same document, will "confirm" a QA complaint that is actually about a different, shared,
out-of-scope element.

**2. The `<html lang>` complaint traced to a wrong URL, exposing a real (separate,
pre-existing) WordPress behavior.** `/nl/search/`, `/de/search/` etc. all returned
`HTTP 301` (`x-redirect-by: WordPress`) to `https://.../search-register/` — **with the
locale prefix silently dropped**. The site's real Search page slug is `search-register`,
not `search`; `/xx/search/` doesn't match any registered page, so WordPress's own
canonical/old-slug redirect resolves it to the nearest real content and redirects to the
bare English URL. Testing the CORRECT URL (`/nl/search-register/`, confirmed as the URL
every real nav link and the language switcher actually use) showed `<html lang="nl">`
correctly, in all 6 locales — the STM/`bi_html_lang_attributes()` code was never broken.
A generic "wrong slug → WP native redirect → locale prefix lost" mechanism is
indistinguishable, from a black-box browser test, from a genuinely broken i18n
implementation. The only way to tell them apart is checking the *actual* registered page
slug and testing that exact URL.

## The one real gap this session found

The `<title>` tag (`document_title_parts`) was never touched by `bi_stm()` at all — WP's
`title-tag` support reads the Page's English `post_title` directly, so `About – a client
Insights` / `Search – a client Insights` stayed English on every locale, on the CORRECT
canonical URLs, independent of both misdiagnoses above. This was the one genuine, in-scope,
previously-undetected gap, fixed in PR #764 with a `document_title_parts` filter + two new
seed keys.

## Technique that made the distinction possible

A temporary, read-only diagnostic PHP script uploaded via FTP (`wp-load.php` bootstrap +
raw `$wpdb` queries — the same established pattern as `bi-diag-869ebn576.php`) directly
queried `wp_stm_strings`/`wp_stm_translations` and called `STM\Cache::get_translation()`
directly with a forced `lang='nl'`, bypassing the whole request-routing/locale-detection
layer. This proved the seed data AND the STM read path were both 100% correct *before* any
URL-routing question was even considered — which meant the bug (if real) had to be
somewhere in how the page/URL resolves to content, not in the translation storage/lookup
itself. Isolating "is the data right" from "is the page serving the right data for this
URL" as two independently falsifiable questions, in that order, is what surfaced the
slug-mismatch redirect instead of chasing a phantom STM bug.

## How to apply

1. When a QA rejection quotes a specific English string as evidence a page is untranslated,
   `grep` for the **translated counterpart** in the same fetched document too, not just
   confirm the English string's presence — then locate both matches' surrounding HTML
   (`site-footer`, `bi-nav`, vs. the actual page's own content divs) before concluding which
   element is actually broken.
2. When a locale-prefixed URL behaves unexpectedly (wrong `<html lang>`, unexpected
   redirect), check headers WITHOUT `-L` first (`curl -I`) — a same-origin 301 with
   `x-redirect-by: WordPress` to a DIFFERENT slug is a strong signal the tested URL doesn't
   match the real page slug, not that the i18n code is broken. Re-test at the real slug
   (found via `get_page_by_path()` in the theme source, or by following the site's own
   internal nav links) before diagnosing further.
3. Separate "is the data right" (direct DB/cache-layer query, bypassing routing) from "is
   the request routed to the right content" (URL/slug check) as two independent
   verification steps — conflating them wastes time chasing the wrong layer.
4. A QA rejection quoting a real, reproducible symptom does not mean its stated root cause
   or its stated failing element is correct — verify both independently, the same rigor as
   verifying a rejection that turns out to be entirely fabricated
   ([[refinement-qa-rejection-comment-verify-independently-not-trust]]).

## Connections

- [[refinement-qa-rejection-comment-verify-independently-not-trust]] — the "QA rejections
  aren't ground truth" precedent this session refines: that case was a *fully false*
  rejection; this case was a *partially true, wrongly attributed* one. Both require
  independent verification, but the correct response differs (reconcile-forward vs.
  targeted follow-up fix).
- [[ftp-fetch-live-plugin-source-to-verify-unvendored-api-assumption]] — the FTP-based
  live-verification technique this session extended into a direct read-only diagnostic
  script for DB/cache-layer inspection, not just reading plugin source.
- [[a client-about-search-i18n-869ebjz6a-pr747-shipped]] — prior session's outcome memory for
  this same task, now superseded by PR #764's title-tag fix and this doc's fuller picture.
