---
title: Account-scoped balance widget masks a per-entity free tier ("false 0")
source: SEO God, task 869ecwc0c, PR #633 (owner/seo-god)
type: pattern
date_integrated: 2026-08-03
tags: [seo-god, ux, free-tier, token-metering, dashboard]
relevance_to_jengo: recurring SaaS-billing-UI class of bug Jengo will keep hitting across
  every project that mixes an account-level paid resource with a per-entity free allowance
---

# Account-scoped balance widget masks a per-entity free tier

## Core Claims

1. A "balance shows 0 but the feature still works" report is not always a metering bug — it
   can be a *display* bug where a gating resource exists but isn't rendered anywhere.
2. The tell: two independently-tracked resources gate the same feature (a cheap/free one
   checked first, an expensive/paid one checked second), but only the paid one has UI.
3. The root cause is usually a scope mismatch: the paid resource is tracked at a coarser
   grain (account/user) than the free resource (per-entity/per-website), so the widget that
   shows the paid number has no natural place to also show the free number — nobody wired it.

## Key Concepts

- **SEO God's actual metering order** (`TokenValidationMiddleware` → `FAQController`):
  `IFreeTierService.CanUseFreeTierAsync` (per-website, max 5 free FAQ + 5 free blog
  generations, `FreeTierService.cs`) is checked *before* the paid `TokenBalanceService`
  balance (per-user/account, `TokensController` → `/api/tokens/balance`). Generation only
  actually blocks once BOTH hit zero.
- **The visible widget was account-scoped, the gating fact was entity-scoped.**
  `TokenBalance.tsx` (rendered once, in `MainLayout.tsx`'s sidebar, visible on every page
  including the dashboard) only ever fetched `/api/tokens/balance` — no `websiteId`
  anywhere in it. A *second*, already-existing component, `FreeTierStatus.tsx`
  (`/api/websites/{id}/free-tier/status`), had the per-website data the whole time, but was
  rendered in a different, unrelated part of the page (or not composed with the balance
  widget at all).

## Architecture / Mechanism

Two independent "can the user proceed" gates on the same button, with independent data
sources and independent UI real estate:

```
FAQ generation allowed  =  freeTier.hasRemaining(website)  OR  paidBalance.total(user) > 0
                                    ↑ per-website                    ↑ per-account
                                    ↑ shown nowhere near the paid balance widget
```

When the paid balance hits 0 first (common — it's shared across every website on the
account, so it depletes faster per-website than a fresh site's free tier), the ONLY visible
number is 0, even though the feature still works via the free-tier gate. Users read "0" as
"broken" or "blocked" because the widget that's supposed to answer "can I still do this"
only ever answers half the question.

## Implications for Jengo

- When a bug report says "balance/counter shows 0 but the action still works", before
  assuming a metering bug: grep the gating middleware/controller for the FULL condition
  (every check ANDed/ORed before the block), not just the one resource the UI happens to
  show. There is very often a second, unrendered gate.
- The fix is almost always additive-UI, not new backend: find whether a sibling
  component/hook already exposes the missing resource (here, `useFreeTierStatus` /
  `FreeTierStatus.tsx` already existed, just not composed with the balance widget), and
  wire it into the SAME visible surface the user is actually looking at — not a different
  page/section that technically shows the number but isn't where the confusion happens.
- Correctly distinguishing "fix the display" vs. "fix the metering" is itself the main
  value: implementing a metering fix for what's actually a display gap wastes a cycle and
  risks changing real deduction behavior the task explicitly said must stay unchanged.
- Naming convention worth carrying forward: don't just add the raw number next to the
  balance — add an explicit "Blocked" state gated on `bothResources === 0`, since a bare
  "0" is exactly the ambiguous signal that caused the original confusion. A number can mean
  "still fine, the other gate covers you" or "genuinely blocked" — those need visually
  distinct states, not just distinct numbers.

## Connections to Existing Knowledge

- [[seo-god-token-balance-free-tier-vs-unmetered-translation]] — the sibling finding from
  the same bug report (translations never priced at all), a business-decision gap rather
  than a display gap; the two were correctly split into separate ClickUp tickets
  (869ecwc0c vs. 869ecxezn) because their correct dispositions (agent-doable UI fix vs.
  the owner pricing decision) were completely different.

## Actionable Takeaways

- On any "shows 0 but works" report, read the FULL gating expression before diagnosing —
  not just the resource the existing UI happens to surface.
- Check for an already-built sibling component holding the missing half of the picture
  before building new backend/data-fetching — SEO God already had `FreeTierStatus.tsx` /
  `useFreeTierStatus` fully built and unused for this purpose.
- Treat "both-resources-zero" as its own explicit UI state, not an inferred reading of two
  separate numbers sitting near each other.
