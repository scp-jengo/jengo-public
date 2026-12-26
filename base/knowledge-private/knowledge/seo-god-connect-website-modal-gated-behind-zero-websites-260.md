---
title: SEO God connect-website modals only reachable when the account has zero websites
source: JengoWork task 260 (seo-god, Shopify connector)
type: pattern
date_integrated: 2026-08-26
tags: [seo-god, frontend, react, connector, shopify, wordpress, medusa, architecture-gap]
relevance_to_jengo: recurring UI-entry-point gap pattern likely to resurface for other connector types
---

# SEO God connect-website modals only reachable when the account has zero websites

## Core Claims

1. `frontend/src/App.tsx`'s `AuthenticatedApp` renders `ConnectWebsiteModal`,
   `ClaimWebsiteModal`, `ClaimMedusaStoreModal`, and `ConnectShopifyModal` — plus the
   `NoWebsiteBanner` that opens them — only inside `{!selectedWebsiteId && (...)}`. Once a
   user has ANY website selected, none of these four modals are mounted anywhere in the
   app, for ANY connector type (WordPress, Medusa, Shopify).
2. This is an architecture-wide gap, not a Shopify-specific one — the Shopify task (260)
   surfaced it via live QA ("an existing user has no entry point to add a Shopify store"),
   but the identical gap exists for adding a second WordPress or Medusa site too.
3. `MultiSiteDashboardPage` (routes `/multi-site-dashboard` and `/multi-dashboard`) is the
   one page in the app that's unconditionally in the nav (`MainLayout.tsx`'s `navGroups`,
   "Overview" group) regardless of `selectedWebsiteId` or website count — making it the
   natural home for an "add another website" entry point.
4. `ConnectShopifyModal` is fully self-contained (`isOpen`/`onClose` only, no `onSuccess`
   needed) since submitting it does a full-page `window.location.href` redirect to
   Shopify's OAuth consent screen — trivial to reuse from a second mount point.

## Implications for Jengo

Task 260's PR (branch `fix/260-shopify-existing-user-entry-point`) fixed this narrowly for
Shopify only — added a "Connect Shopify Store" button to `MultiSiteDashboardPage` reusing
the existing `ConnectShopifyModal` unchanged — deliberately leaving WordPress/Medusa's
identical gap untouched (task scope was Shopify-only; touching the other two would have
been scope creep beyond what task 260's Done-when asked for).

**If a future task reports "existing user can't add a second WordPress/Medusa site"**,
this is the same root cause and the same fix shape applies: add a button on
`MultiSiteDashboardPage` opening `ConnectWebsiteModal`/`ClaimWebsiteModal`/
`ClaimMedusaStoreModal` respectively. Don't re-diagnose from scratch — the App.tsx gate
condition is the shared cause across all three connector types.

## Secondary finding: base repo's frontend/node_modules was a stub, not a real install

Before running `npm install` fresh in the task worktree, an attempt was made to save time
by creating a Windows junction (`New-Item -ItemType Junction`) pointing the worktree's
`frontend/node_modules` at the base repo's (`C:/projects/seo-god/frontend/node_modules`).
The base repo's `node_modules` turned out to contain only a `.tmp` directory (1 item) —
not a real dependency tree — so `tsc -b` immediately failed with `Cannot find type
definition file for 'vite/client'`/`'node'`. Before junction-linking any `node_modules`
directory to save install time, verify the source actually has a completed install
(`Get-ChildItem node_modules | Measure-Object` returning more than a handful of items) —
don't assume a sibling worktree/base-repo checkout has one just because the directory
exists.

## Connections to Existing Knowledge

- [[seo-god-github-cli-tokens-revoked-pr-creation-blocked]] — same session hit this too;
  branch pushed via SSH, PR had to be left for a human to open via GitHub's own
  `pull/new/<branch>` URL.
- Relates to the general "stale-comment-claiming-shared-content-locates-missing-wiring"
  pattern memory: the QA comment's "no entry point" complaint located a genuine wiring gap
  the same way a stale "already used elsewhere" code comment would.
