---
title: a client-platform's per-template footer CTA gate is a recurring incomplete-cleanup source, not a "different footer" bug
source: task 869er48np (a client Insights), refinement session, 2026-08-28
type: pattern
date_integrated: 2026-08-28
tags: [a client-insights, wordpress, php, react, refinement, footer, cta, technical-debt]
relevance_to_jengo: how to correctly diagnose "this page uses a different footer" reports on this repo, and a general lesson about templates carrying a page-local override the shared component's exclusion list never got cleaned up alongside
---

# The footer isn't forked — a gate flag plus an un-cleaned page-local override is

## Core finding

`wordpress/theme/footer.php` on a client-platform is genuinely a single shared
component, included via plain `get_footer()` on every template, and correctly
swapped as one unit (`#bi-footer-chrome`) on client-side soft-nav too
(`pageSwap.ts`'s `swapFooterChrome()`). There is no second footer file. Its
"Continue exploring" CTA band (`.bi-reg-bar`) is conditionally suppressed per
template via one flag:

```php
$bi_footer_has_own_closing_cta = is_page_template( 'page-bcc.php' )
    || is_page_template( 'page-collection.php' )
    || is_post_type_archive( 'bcc_type' );
```

This flag exists because those three templates each ship their **own**
page-local closing-CTA section (`.bi-bcc-cta`, `.bi-col-cta`, `.bi-types-cta`),
predating the shared band, to avoid a double CTA. The intended long-term state
(confirmed by commit `d84c5160`, which did exactly this for the homepage) is:
delete the page-local CTA, drop that template from the gate list, let the
shared band render everywhere. Nothing enforces that this happens for every
entry in the gate list at the same time — each template's cleanup is its own
PR, on its own schedule, so the codebase can (and did) sit for weeks with some
templates fixed (homepage) and others not (BCC page, still broken; a client/
`page-collection.php`, tracked separately as 869er48n7; `archive-bcc_type.php`,
untracked until this session, filed as 869er4hnu).

**A bug report describing this as "this page uses a different footer variant"
is describing the SYMPTOM, not the mechanism.** The actual defect is always:
(a) this template is still in the gate's exclusion list, and (b) this
template's own page-local CTA block was never deleted. Both a PHP page
(`page-bcc.php`) and its React "owned" mirror (`BccPage.tsx`, which the
project's own convention documents as mirroring the PHP markup 1:1) carry the
duplicate CTA and must be fixed in lockstep — the React mirror never renders
the footer itself (that stays server-rendered, swapped as chrome), only the
page-local duplicate CTA sitting inside the page body.

## Diagnostic recipe (reusable, no live site access needed)

1. Find the shared component's inclusion point (`get_footer()` / equivalent)
   and confirm it's genuinely unconditional and singular — rule out "two
   footer files" before looking for a conditional-exclusion mechanism.
2. `grep` the shared component for a per-template/per-post-type conditional
   (`is_page_template`, `is_post_type_archive`, a feature flag) gating the
   specific section the bug report describes as "missing" or "wrong order."
3. If found, check every entry currently gated out — `git log --oneline
   -- <that file>` for a commit that removed one entry from the list (like
   `d84c5160` did) is direct proof of the intended fix shape and confirms this
   is a known, repeatable pattern rather than a one-off bug.
4. For each remaining gated-out template, grep that template's own source for
   a page-local CTA/section using the SAME functional copy ("Continue
   exploring", "Ready to explore...") under its own CSS class — that's the
   duplicate blocking the cleanup.
5. Check for a React "owned page" mirror of that template (this repo's
   `PublicRouter.tsx` `OWNED_PAGE_READERS` pattern) and confirm/flag it
   carries the identical duplicate block, since it must be fixed in the same
   PR or the soft-nav render will diverge from the hard-load render.
6. **Don't stop at the one entry the ticket names** — enumerate every entry
   still in the gate's exclusion list (grep the boolean condition itself, not
   just the ticket's own page) and check whether each one already got its
   cleanup commit. Any that haven't are the same bug, independently
   discoverable, and worth a separate ticket rather than silent scope creep
   into the one being refined.

## Implications for Jengo

When a refinement or review ticket on this repo describes a page as using "a
different footer" or "a different variant" of a shared chrome element, check
for a gate-flag-plus-uncleaned-local-override pattern before assuming a
structural fork exists. And when the pattern is confirmed for the reported
page, always sweep the gate's full exclusion list for untracked siblings
before closing out — this is exactly the class of finding the Non-Neglect
principle exists for, and it's cheap to check once the gate flag is already
in front of you.

## Connections to Existing Knowledge

- [[a client-footer-reg-bar-margin-collision-empty-band]] — same `footer.php`
  file, same CTA band, different failure mode (CSS spacing collision when the
  band was first added sitewide, vs. this session's gate-list incomplete
  cleanup). Read together for a fuller picture of this file's fragility.
- [[stale-comment-claiming-shared-content-locates-missing-wiring]] — same
  family of bug: code that LOOKS shared/wired-up on the surface but isn't,
  for one specific untreated case.
