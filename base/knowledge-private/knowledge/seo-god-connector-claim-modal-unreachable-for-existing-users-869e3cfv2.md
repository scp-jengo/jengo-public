---
title: SEO God connector-claim modals become unreachable once a user has a selected website
source: JengoWork task 261 (ClickUp 869e3cfv2), live-prod QA on 2026-08-26
type: pattern
date_integrated: 2026-08-26
tags: [seo-god, frontend, react, dead-end-ui, connector, medusa, shopify, wordpress]
relevance_to_jengo: recurring gap-class across every SEO God website-connector task; explains why task 260 (Shopify) will hit the identical bug
---

# SEO God connector-claim modals become unreachable once a user has a selected website

## Core Claims

1. In `frontend/src/App.tsx`, all four "connect a website" modals (`ConnectWebsiteModal`,
   `ClaimWebsiteModal`, `ClaimMedusaStoreModal`, `ConnectShopifyModal`) are only ever mounted
   inside `{!selectedWebsiteId && (...)}`, triggered from `NoWebsiteBanner`.
2. Because a single-website account auto-selects on load and a multi-website account is
   redirected to `WebsitePickerPage` before that block is even reached, `!selectedWebsiteId`
   is realistically only ever true for a **zero-website** account.
3. Result: an account that already has one or more websites has **no UI path at all** to add
   another website of any connector type — WordPress, plain claim, Medusa, or Shopify — through
   the main app flow.
4. `InformationPage.tsx` (`/info`) has a "Connect Another Website" panel with an "Add Website"
   button, but it just links to `/settings` — and `SettingsPage.tsx` contains zero website-connect
   UI. The button is a dead end for every connector type, not a Medusa-specific gap.
5. Each connector's own claim/connect modal is otherwise fully self-contained
   (`isOpen`/`onClose`/`onSuccess` props, no dependency on the `!selectedWebsiteId` gate), so it
   drops into any page with zero backend or modal-internals changes — only the entry point was
   missing.

## Implications for Jengo

- Task 261 (Medusa connector) and task 260 (Shopify connector) both shipped fully working
  backend + modal implementations months apart, and both were independently QA'd as "existing
  users can't claim a store from the dashboard" — because it's the same one root cause
  (`NoWebsiteBanner`'s mount gate), not two separate bugs.
- Fixed for Medusa in PR (branch `fix/869e3cfv2-medusa-existing-user-claim`) by adding a
  standalone "Connect a Medusa Store" panel directly to `InformationPage.tsx` with its own local
  `useState` + a `handleMedusaConnected` success handler that mirrors `App.tsx`'s
  `handleWebsiteConnected` (set selected website, refetch `/api/websites`).
- **Left deliberately unfixed, flagging for whoever picks up task 260 or any future connector
  task:** the WordPress "Add Website" dead link on the same panel, and the fact that
  `ConnectShopifyModal`/`ClaimWebsiteModal`/`ConnectWebsiteModal` still have no existing-user
  entry point either. The narrowly-scoped fix pattern (drop the modal into `InformationPage`
  with local state) applies identically to all three — don't rediscover this from scratch.
- A more thorough fix would lift a single generic "add another website" affordance (maybe a
  dropdown offering all 4 connector types) rather than one bespoke panel per connector — worth
  proposing to the owner if a 3rd connector task hits the same gap.

## Connections to Existing Knowledge

- Distinct from, but discovered via the same "returned to TODO with a partial QA comment" flow
  as `seo-god-github-cli-tokens-revoked-pr-creation-blocked.md` — the same task hit both issues
  (a real, agent-fixable UI gap, and a repo-wide human-only PR-creation blocker) independently.

## Actionable Takeaways

- Before implementing any future SEO God "connect a new website type" task, check
  `InformationPage.tsx` / `App.tsx` for this exact gate pattern rather than assuming a shipped,
  reviewed connector automatically has a working existing-user entry point.
