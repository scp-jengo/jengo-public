---
title: Converting a Vite/React SPA to EN-default + NL i18n - typed keys, a TS-AST hardcoded-text scan and a Playwright check make "all strings converted" provable
source: JengoWork task 5684 (Jengo Calendar CAL-22, PR #5 owner/jengo-calendar), 2026-10-17
type: pattern
date_integrated: 2026-10-17
tags: [i18n, react-i18next, i18next, typescript, playwright, jengo-calendar, verification]
relevance_to_jengo: every "make X multilingual" ticket (JengoMail 3232 has zero infrastructure, same shape) needs the same proof that nothing was missed; grep-for-t() reviews are blind to the things below.
---

# i18n conversion kit (Jengo i18n standard v1, react-i18next)

## What was built
`src/i18n/locales/{en,nl}.json` + `.meta/nl.json`, `src/i18n/index.ts` (init, `LANGUAGES`,
`setLanguage`, `useLocale`), `format.ts` (Intl helpers), EN|NL switch, README section, and three
scripts under `frontend/scripts/`: `check_i18n.py`, `jsx_text_scan.mjs`, `verify_i18n.py`.

## Claims that held up
1. **Typed keys turn the build into a missing-key check.** `declare module 'i18next' {
   interface CustomTypeOptions { resources: { translation: typeof en } } }` (en.json imported with
   `resolveJsonModule`) makes `t('no.such.key')` a `tsc` error, including template-literal keys such as
   ``t(`wizard.steps.${step}`)`` when the union of steps matches existing keys. Plural keys
   (`x_one`/`x_other`) are accepted as `t('x', { count })`.
2. **Use the TypeScript AST, not a regex, to find hardcoded UI text.** A regex over `>text<` flagged
   generic type parameters (`Set<string>` across lines) and the `x` multiplication glyph (U+00D7 sits
   inside the Latin-1 letter range `À-ɏ`). `ts.createSourceFile(..., ScriptKind.TSX)` and
   visiting `JsxText`, string-literal `JsxExpression` children and `title|aria-label|placeholder|alt`
   attributes gave zero false positives and caught every seeded negative test. `typescript` is already a
   devDependency, so the helper is a 40-line `.mjs` that prints JSON to the Python checker.
3. **Negative-test the checker**: seed a dropped nl key, a hardcoded string, a dead key and a placeholder
   mismatch, confirm each is reported, restore. A check that has only ever printed "0 errors" is unproven.
4. **Two plurals in one sentence** ("2 shifts - 8.5 hours"): do not build one key with two counts. Two keys
   (`shiftCount_*`, `hours_*`) joined by a fixed separator; for the float use `count` (selects the plural
   form) plus a separate pre-formatted variable (`{{hours}}`) so display formatting stays `Intl`.
5. **Bold name inside a sentence** -> `<Trans i18nKey components={{ strong: <strong /> }} values>`;
   the catalog keeps the whole sentence (word order is the translator's, not the component's).
6. **i18next v26 with inline resources**: `initAsync: false` and `react: { useSuspense: false }` give a
   synchronous `t()` before first render; set `document.documentElement.lang` at init and on
   `languageChanged`.
7. **Playwright gotcha**: `inner_text()` returns CSS-transformed text (`text-transform: uppercase/
   capitalize` in this app's headings, month names, weekday heads), so exact-case assertions fail
   spuriously. Assert on `text_content()` or lower-case both sides.
8. **Cache-first PWA assets**: the service worker serves `/manifest.webmanifest` cache-first, so a manifest
   edit never reaches installed PWAs without bumping `CACHE_VERSION` (v1 -> v2).

## Decisions worth remembering
- NL catalog = the existing Dutch copy verbatim (Dutch UI unchanged); EN is the new translation. `.meta`
  therefore marks NL as `machine` although the provenance is really reversed - flagged in the PR.
- Task asked for `src/i18n/locales/`; SPEC section 2 wants `en.json` directly in an `i18n/` dir and the
  shared `jengo-i18n-check.py` only scans dirs literally named `i18n`. Followed the task, shipped an own
  checker, said so in the PR.
- Backend must not own display text: `(zonder titel)` became `null` and the frontend translates it; a
  fallback string in the API is an i18n bug waiting to happen (also affects text the UI echoes).
- Text the frontend writes into external systems (Google event description, "Meeting: <title>") is
  generated in the language active at creation time - decided and documented, not accidental.

## Connections
- [[jengo-i18n-spec-reconcile-against-shipped-siblings-3515]] - the standard this follows.
- [[i18n-review-antipatterns]] - plural sidecar / concatenated tokens / dead keys, all enforced here by tooling.
- [[jengomail-zero-i18n-infrastructure-3232]] - next likely consumer of this kit.

## Review addendum (2026-10-17, reviewer session, PR #5 merged 712b2cc)
- **A second client type mirrored the changed API field and stayed stale.** The backend now sends `title: null`
  for untitled events; the implementer widened `CalEvent.title` to `string | null` but `ShiftConflict.title`
  (the shift-preview conflict list, same Google-event source) stayed `string`. It compiles clean because
  `c.title ?? t('common.untitled')` is legal on a non-nullable type, so neither `tsc` nor the PR's own checks
  flag it. When a payload field becomes nullable, grep the client for EVERY type that mirrors it, not just the
  one the failing render path uses. Fixed in-review (one line), no re-implementation round needed.
- **Check the topbar on a phone viewport.** Adding a control to a flex-wrap topbar is invisible at 1280px;
  at 390px the topbar went to three rows (143px). Cheap to catch: own Playwright script, `docScrollWidth`
  vs `innerWidth` plus a screenshot, at 390 and 768.
- **Review-session auth**: when the local `gh` identities are dead, a PAT fetched from the vault works for read, push-to-PR-branch and merge; never write it to a shared temp location.
