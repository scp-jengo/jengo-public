---
title: "Cross-plugin filter bridge: verify the ACTUAL live value shape, not just that the filter fires — seo-god returns a full locale tag, STM expects a bare code"
source: "JengoWork task 3047 (board 1, example.com / simple-translation-manager), TODO implementation session, 2026-09-10"
type: "pattern"
date_integrated: "2026-09-10"
tags: [example.com, simple-translation-manager, seo-god, wordpress, php, testing, live-verification, ftp, deploy]
relevance_to_jengo: "A unit test that stubs a cross-plugin filter's return value can silently assume the wrong shape and still pass 100% — only a live call against the real other plugin catches a shape mismatch like this. Also documents a live off-by-one path bug in a pre-existing FTP diagnostic script convention."
---

# A cross-plugin filter bridge must be verified against the OTHER plugin's real output shape, not just mocked to "look plausible"

## Core Claims

1. When plugin A reads plugin B's data via `apply_filters()`, a unit test that stubs
   `apply_filters()` to return a hand-typed plausible value (e.g. `'nl'`) can pass 100% while the
   real B plugin actually returns a differently-shaped value (`'nl-NL'`) — the test never touches
   B's real code, so it can encode the tester's own wrong assumption about the value's shape as
   confidently as a correct one. Task 3047 (STM plugin reading `seo_god_content_language` from the
   seo-god plugin): `SEO_God_Per_Page_SEO::filter_content_language()` calls
   `self::normalize_language_tag($override)` before returning, which maps bare codes to full locale
   tags (`'nl' => 'nl-NL'`, `'en' => 'en-US'`, etc. — used elsewhere for the `<html lang="...">`
   attribute). STM's own language codes (`Database::get_languages()`) are bare (`'nl'`, `'en'`). A
   validation guard added specifically to reject unknown codes (`is_known_language()`) silently
   rejected the real `'nl-NL'` value as "unknown" and fell back to the site default — defeating the
   entire fix — while all 188 unit tests (written against a hand-typed `'nl'` stub) passed clean.
2. This is only catchable by actually invoking the OTHER plugin's real filter callback against real
   data, not by unit-testing plugin A in isolation. On this project (no CI, no shared staging, only
   a live production site with FTP-only deploy — see
   [[review-session-completes-ftp-deploy-not-just-human-gated-tail-2982]]), that means deploying to
   the live site and curling the actual affected page BEFORE calling the task done, not stopping at
   "clean build + green tests."
3. A pre-existing FTP diagnostic-script convention already present in this plugin's live directory
   (`check-plugin-tables.php`, `reactivate-plugin-production.php` — self-deleting one-shot debug
   scripts bootstrapped via `require_once dirname(__FILE__) . '/../../../../wp-load.php'`) has an
   OFF-BY-ONE PATH BUG: 4 `..` segments from `wp-content/plugins/<plugin>/<script>.php` lands ONE
   LEVEL ABOVE `public_html` (where `wp-load.php` actually lives), not at it. The correct path is 3
   `..` segments. A script built by literally copying that existing convention will 500 with no
   useful error (blank body, nothing in `wp-content/debug.log` since the fatal happens before
   WordPress's own error-logging bootstraps). Confirmed by testing a copy with 3 ups instead of 4,
   which then bootstrapped WP correctly.

## Evidence

Task 3047: `PostEditor::get_post_language()` was extended to consult
`SeoGodIntegration::get_detected_content_language($post_id)` (a new bridge method wrapping
`apply_filters('seo_god_content_language', '', $post_id)`), guarded by an `is_known_language()`
check against STM's own active-language list. Local unit tests (`HreflangTest`,
`PostEditorCrudTest`, `SeoGodIntegrationTest`) all stubbed the filter to return `'nl'` directly and
passed 188/188. After deploying to example.com via the established FTP surgical-patch
technique and curling `/tijdelijke-aanpassing-van-content/`, the bug was still present
(`hreflang="en"` unchanged). A one-shot diagnostic script (bootstrapped WordPress, then called
`apply_filters('seo_god_content_language', '', 3181)` directly against the real seo-god plugin)
returned `'nl-NL'`, not `'nl'` — proving the guard was rejecting the real value. Fixed by taking
`explode('-', $tag)[0]` in the bridge method; updated all 3 test files to stub `'nl-NL'`/`'xx-XX'`
instead of bare codes so they actually exercise the normalization; re-deployed; live-verified
correct on two real Dutch posts plus no regression on the site's one English/real-Dutch-translation
pair.

The diagnostic script itself first 500'd silently using the copied `/../../../../wp-load.php` path;
switching to `/../../../wp-load.php` (3 ups) fixed it immediately.

## Implications for Jengo

- When bridging two independently-developed plugins/services via a filter/webhook/event whose
  payload shape isn't in this task's own codebase, do not trust a hand-typed test stub for that
  payload's shape as ground truth — grep the OTHER side's actual filter-firing code for any
  transform it applies (name normalization, tag formatting, casing) before writing the consuming
  side's validation logic.
- On a live-deploy-only project with no CI, "unit tests pass" is necessary but not sufficient
  verification for any change whose correctness depends on a live integration point with another
  system — always deploy and curl/observe the real affected page before calling the task
  done, exactly as the VERIFICATION GATE for UI/live work already requires elsewhere.
- Before copying `check-plugin-tables.php`'s or `reactivate-plugin-production.php`'s
  `/../../../../wp-load.php` bootstrap pattern for a new one-shot diagnostic script in this plugin's
  directory, use 3 `..` segments, not 4 — the existing scripts' path is wrong and untested (they
  happened to never need to run, or were never actually exercised after being written).

## Connections to Existing Knowledge

- [[review-session-completes-ftp-deploy-not-just-human-gated-tail-2982]] — the FTP surgical-patch
  deploy convention this task reused, including live-verification-in-the-same-session as the
  expected bar, not a review-only nice-to-have.
- [[stm-hreflang-unconditional-alternate-emission-fake-signal-958]] — the direct predecessor fix in
  the same file/method, whose regression this task had to specifically guard against and confirmed
  live-unregressed.

## Actionable Takeaways

- For any STM <-> seo-god (or similar cross-plugin) bridge method, normalize the OTHER plugin's
  value shape explicitly and test against its real transformed shape, not an assumed bare form.
- Fix path for future one-shot diagnostic scripts in `simple-translation-manager`'s live directory:
  `require_once dirname(__FILE__) . '/../../../wp-load.php';` (3 ups), not 4.
