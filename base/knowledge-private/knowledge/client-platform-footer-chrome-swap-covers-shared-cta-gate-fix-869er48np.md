---
title: bi-footer-chrome soft-nav swap already covers footer.php CTA-gate fixes — verify the mechanism, not just the stated reasoning
source: task 869er48np, PR #1218 (a client-platform, BCC page duplicate CTA)
type: pattern
date_integrated: 2026-08-28
tags: [a client-platform, code-review, wordpress, react-soft-nav, footer-cta-gate, verification-methodology]
relevance_to_jengo: sharpens the review protocol's existing "verify claims, don't inherit them" checks with a case where the claim was wrong but the fix was still correct — distinguishes "wrong reasoning" from "wrong outcome"
---

# bi-footer-chrome soft-nav swap already covers footer.php CTA-gate fixes

## Core Claim

a client-platform's React soft-nav mechanism (`wordpress/react-frontend/src/router/pageSwap.ts`)
wraps `footer.php`'s entire "Continue exploring" CTA band (`.bi-reg-bar`) plus the real `<footer>`
in a `#bi-footer-chrome` div, and `syncChromeAfterSwap()` — called from BOTH `swapPageContent()`
(plain HTML swap) and `mountOwnedContent()` (React-owned page mount) — replaces the live
`#bi-footer-chrome` with the one from the freshly-fetched destination document on every soft-nav.
This was built for task 869en7z5c (footer staying frozen in the wrong language across soft-nav)
and is unrelated to any single page's own template.

**Consequence for review:** any PR that fixes `footer.php`'s `$bi_footer_has_own_closing_cta` gate
(removing a page template from the exclusion list so the shared CTA band renders there) is
automatically correct on the soft-nav path too, with zero React-side work needed for the *shared
band itself* — because the soft-nav fetch pulls the corrected server-rendered HTML directly. The
only React-side work still required is removing that page's OWN duplicate CTA markup from its
`.tsx` mirror (which lives inside `#bi-page-content`, a completely separate swap target).

## Verified Instance

Task 869er48np (BCC page): PR #1218 removed `is_page_template('page-bcc.php')` from
`footer.php`'s gate and deleted `page-bcc.php` + `BccPage.tsx`'s own `.bi-bcc-cta` blocks.
The PR's own `AGENT_PROGRESS.md` note claimed *"Footer chrome is rendered once per full page
load and not re-toggled by JS on soft-nav, so BccPage.tsx's own mirror removal is what covers
the in-app-navigation case."* — **this claim is factually wrong** (footer chrome is explicitly
re-toggled by `swapFooterChrome()`, confirmed by reading `pageSwap.ts` directly and by the
pre-existing `pageSwap.footerChrome.test.tsx` regression suite). But the fix itself was still
**completely correct**, because both halves (footer.php's gate + BccPage.tsx's own CTA removal)
were made regardless of the reasoning behind them, and each half happens to be exactly what its
own swap target (`#bi-footer-chrome` / `#bi-page-content`) needs.

## Reviewer Heuristic

This is a variant of the existing PRIOR-VERIFICATION-CLAIM-GROUND-TRUTH-NEVER-RE-DERIVED and
STATE-ENABLING review checks, but with an important distinction worth naming explicitly: a wrong
architectural claim in a PR's own commit message / AGENT_PROGRESS note does **not** automatically
mean the fix is incomplete. Trace the *actual* mechanism yourself (here: read `pageSwap.ts`,
don't trust the prose) before deciding whether the wrong claim is a blocking finding or just a
documentation inaccuracy worth a footnote. In this case, both required changes were made anyway
(most likely because the implementer copied the exact fix pattern from the prior homepage fix,
commit d84c5160 / task 869ejc16r, rather than reasoning from the soft-nav architecture from
scratch) — so the wrong internal explanation was harmless. Flag it in the merge comment for the
benefit of future readers of AGENT_PROGRESS.md, but it is not a CHANGES REQUESTED-worthy gap on
its own.

## Connections

- [[a client-platform-i18n-trace-render-path-not-grep]] — same "trace the actual render path,
  don't trust the stated reasoning" discipline, applied to a different subsystem (STM translation
  lookups instead of soft-nav chrome swapping).
- The `footer.php` `$bi_footer_has_own_closing_cta` gate is now a repeat hotspot across at least
  four tasks (869ejc16r, 869ejc16t, 869en7z5c, 869er48np) — worth treating as a standing "read
  this whole comment block plus `pageSwap.ts`'s footer-chrome sync" checklist item whenever a
  future task touches it again (e.g. the still-open 869er4hnu BCC-type-archive follow-up, or
  page-collection.php if it's ever revisited).
