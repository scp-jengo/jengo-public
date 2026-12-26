---
title: STM's Hreflang::inject() emitted an alternate for every active language regardless of whether a translation exists — fake hreflang signal, not just a homepage bug
source: JengoWork task 958 (board 1), TODO implementation session, 2026-08-30
type: discovery
date_integrated: 2026-08-30
tags: [wordpress, simple-translation-manager, stm, hreflang, seo, example.com, i18n, deploy-drift]
relevance_to_jengo: a second, independent confirmation that "the reported symptom on page X" and "the actual defect" can be different scopes — the task named the homepage, the real bug was systemic across every untranslated page on the site
---

# STM Hreflang::inject() fake-signal bug (task 958)

## Core Claims

1. Task 958 reported example.com's homepage declaring `hreflang="nl"` pointing at
   `/nl/`, which 301-redirects straight back to the English homepage — a "fake
   localization signal" that tells crawlers/AI engines a Dutch version exists when it
   doesn't. The task framed this as homepage-specific.
2. Live investigation showed the bug is NOT homepage-specific: `Hreflang::inject()`
   (the STM plugin's hreflang-tag generator) built a language-prefixed URL for
   **every active language, on every page**, with zero check that a translation
   actually exists for that specific page. An ordinary untranslated blog post also
   declared `hreflang="nl"`; its `/nl/...` variant returned `200 OK` but silently
   fell back to English content — a fake signal in a different, sneakier shape (no
   redirect to trip a crawler's suspicion, just wrong content behind a real URL).
3. The live deployed plugin file was confirmed to be the plugin's literal
   **Feb 2026 "Initial commit"** (git hash `dda840c`) plus two prior surgical FTP
   patches (tasks 278, 929) — 66 commits behind `origin/master`. Its hreflang
   generator has an entirely different, simpler structure than git master's (no
   singular/post-aware branch at all, always builds the URL from a bare canonical
   path) — a fix written only against git master would not have applied to what's
   actually running live. This is a second, independent confirmation of the
   deploy-drift pattern from tasks 278/929/726/727/760.
4. The real fix (`has_translated_content()`): a non-default-language hreflang
   alternate is only emitted when the underlying content actually exists — for
   singular content, either the post is natively written in that language
   (`PostEditor::get_post_language()`) or a saved translation row exists
   (`PostEditor::get_post_translation()`); for non-singular requests (archives, the
   posts-index front page), there is no single post to check against, so only the
   default language + `x-default` are ever emitted there.
5. The same broken pattern (locale route promising translation, serving default-language
   passthrough) looked like a plugin-family bug, not a single-site defect; a companion task
   tracks an automated-detection feature for this pattern site-wide.

## Key Concepts

- **hreflang alternate ≠ "language is active."** STM's language-activation table
  (`stm_languages`, `is_active=1`) answers "should this language appear in the
  switcher/admin UI at all" — it says nothing about whether any given PAGE has
  content in that language. Conflating the two is the root cause: the hreflang
  generator was iterating the languages table and blindly building a URL, instead
  of iterating the languages table and asking "does *this page* have this
  language."
- **A redirect-shaped fake signal reads as more obviously broken than a
  silent-fallback one.** The homepage case (301 → English homepage) is visually
  suspicious to anyone curling it. The blog-post case (200 OK, same English title,
  no redirect) looks completely normal unless you diff the title/content against
  the English original — worth checking BOTH shapes whenever auditing an i18n
  claim, not just the one the bug report happened to describe.

## Architecture / Mechanism

Live and git-master `Hreflang::inject()` differ structurally (live has no
`is_singular()`/`$post` branch, git master does via `Frontend::get_base_permalink()`),
so the `has_translated_content()` gate had to be hand-ported into BOTH — a patch
written only against git master's richer structure will not compile-drop onto the
live file's simpler one. See [[seo-god-stm-multilingual-278-testing-vault-misfile-corrected]]
for the working FTP credential (see vault) and the surgical-patch/
version-suffix convention (`+958` appended this round) this fix followed.

## Implications for Jengo

- When a task reports a locale/hreflang bug on ONE named page, check whether the
  underlying generator is page-scoped or site-wide before scoping the fix to just
  that page — the fix here ended up being more valuable applied site-wide (every
  untranslated post) than the homepage-only interpretation the task description
  implied.
- For any future example.com (or other STM-plugin site) hreflang/i18n task:
  don't trust that git master's `class-hreflang.php` shape matches what's live —
  always diff the live file (FTP fetch) against git master's structure, not just
  its content, before writing a patch.
- If a future task touches any other STM-plugin-family site, this exact `has_translated_content()` gate is very likely
  the same fix needed there too — check before re-diagnosing from scratch.

## Connections to Existing Knowledge

- [[ownernl-dutch-hreflang-929-testing]] — the direct predecessor: fixed
  the missing `class-hreflang.php` deployment and a silent REST 500, translated 2
  pages, and explicitly flagged the front-page gap ("no single page to translate
  for it") as an unaddressed follow-up. This task is that follow-up.
- [[seo-god-stm-multilingual-278-testing-vault-misfile-corrected]] — established
  the working FTP credential and the surgical-patch/version-suffix convention this
  fix reused.
- [[stm-registered-rest-route-missing-callback-method-silent-500-929]] — same site,
  same era, a different silent-failure shape in the same plugin.

## Actionable Takeaways

- PR #38 (git master, `owner/simple-translation-manager`) + a live FTP
  patch both ship the same `has_translated_content()` gate. Verified live via curl
  before/after on 3 page classes (homepage, untranslated post, 2 genuinely
  translated pages) — see the ClickUp comment on task 958 for the exact evidence.

## Update 2026-08-30 (review round)

Independently re-verified before merging PR #38: cloned the branch, ran
`composer install` + `vendor/bin/phpunit` locally (180/180, matching the claim,
not just trusted it), `phpcs` clean, and re-curled the live site fresh —
homepage/untranslated-post no longer declare `hreflang="nl"`, genuinely
translated pages still do. `gh compare` confirmed 0 behind master, mergeable,
non-draft. Merged via vault entry (per
`seo-god-github-cli-tokens-revoked-pr-creation-blocked.md` — this is a
`owner`-owned repo, same fix applies here even though the task's own
board isn't SEO God).

Two adjacent, out-of-scope observations surfaced by the live re-check, not
blocking, not filed as follow-up tasks (too minor to warrant one on their
own — worth folding into a future i18n pass on this site instead of a
standalone ticket):
- A genuinely-translated page's `/nl/{slug}/` URL 301-redirects to
  `/{slug}/?lang=nl` rather than serving directly at the `/nl/` path — this is
  NOT a fake signal (the final content is real, correctly-translated Dutch),
  just an extra redirect hop.
- That same final rendered page still has `<html lang="en-US">` — the
  `lang` attribute never reflects the active STM language, even when the
  visible content is fully Dutch. Separate bug class from this task
  (hreflang `<link>` tags vs. the `<html lang>` attribute), same site.
