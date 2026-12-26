---
name: a client-nav-labels-hardcoded-not-token-driven-869ev64m0
description: a client-platform header nav labels (EN/Search/Info) hardcode font-size:11px instead of var(--bi-size-button) — a live "oversized" report can't be a code-value bug, check deploy-drift/live computed style first
metadata:
  type: project
---

Refining task 869ev64m0 (live meeting FS3VJT, 2026-09-03: homepage header text
"too large", hero-to-description gap "too big" in ≥2 spots) surfaced a
structural inconsistency in `a client-platform`'s header CSS worth knowing
before touching it again.

**Finding:** `.bi-nav__lang-trigger`, `.bi-nav__search-toggle` (`nav.css`) and
`.bi-nav__icon-label`/`.bi-tour-trigger-icon` (`brand-home.css`/`tour.css`) —
the "EN" language code, Search, Ask AI and Info labels in the header — all
hardcode `font-size: 11px` as a literal value. Sibling small-button-style
components elsewhere in the same theme (`.bdb-cat-nav-card__stats`,
`.bdb-cat-nav-card__browse`, generic CTAs) instead read
`font-size: var(--bi-size-button, 11px)`, which is admin-configurable via
Brand Style (`BrandStyle.php`'s `size_button` field, `Admin/BrandStyleAdmin.php`).

**Why it matters:** a live bug report that these header labels render "too
large" cannot be explained by a wrong value in this repo — the code already
says 11px, matching the token default exactly. Before assuming a CSS value
needs to change, check the LIVE site's actual computed `font-size` for these
elements (DevTools or a computed-style diff harness) — the live discrepancy
is more likely deploy-drift (production serving stale/different CSS) than a
source-level bug. See [[a client-desktop-autohide-header-plus-inertial-scroll-settle-playwright-869ervwz0]]
and the sibling `a client-brand-skin-scoped-override-plus-cascade-verify-869etqypm.md`
for the established pattern of verifying computed style against real enqueued
CSS before trusting either the bug report's framing or a code-only read.

**Second finding (grounded, not speculative):** the homepage's stacked hero
layout (`body.bi-brand-skin.home .bi-hero-cinema` at `≤1024px`, in
`brand-home.css` ~line 503-559) puts the car photo in a fixed-height block
(`.bi-hero-cinema__sequence`, `height: clamp(240px, 46vw, 430px)`) directly
above `.bi-hero-cinema__copy`, which then adds `padding: 40px 22px 46px`
before its first child `.bi-hero-cinema__eyebrow` (`margin-bottom: 24px`)
and only then the title (`.bi-hero-cinema__title`, e.g. "Type 21"). That
compounds to ~65px+ of dead space between the photo's bottom edge and the
title text on tablet/mobile — a concrete, code-grounded explanation for the
"gap too big" half of this ticket. The task's own report named "at least two
spots" without specifying the second one; refinement couldn't find a second
confirmed occurrence of the same photo-then-description pattern elsewhere on
the homepage from a code read alone, so the ticket asks the implementer to
confirm live before generalizing the fix.
