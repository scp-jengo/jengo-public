---
title: A bug report's "same pattern" affected-file list can be over-scoped — verify each file individually before restyling
source: task 801 (SEO God, "Payment page (and 7 other pages) render light-themed inside the dark app shell")
type: pattern
date_integrated: 2026-08-27
tags: [qa, ui, dark-mode, tailwind, verification, scope-discipline]
relevance_to_jengo: prevents unnecessary/regressive restyling work on files that were never
  actually broken, and keeps the PR diff scoped to files with real evidence of the defect
---

# Bug report affected-file lists can be over-scoped

## Core Claim

the owner's QA bug report named 8 pages as having "the same light-first pattern" causing a
dark-shell/light-content mismatch (root cause: `frontend/tailwind.config.js` had no
`darkMode: 'class'`, so `dark:` Tailwind variants only activated when the visitor's OS
preferred dark). Grepping and reading each of the 8 files individually showed only 3
(`PaymentPage.tsx`, `PaymentSuccessPage.tsx`, `PaymentCancelledPage.tsx`) actually had the
light-first `min-h-screen bg-gradient-to-br from-*-50 ... dark:...` pattern that breaks under
`media`-mode dark variants. The other 5 (`SettingsPage.tsx`, `ContentSettingsPage.tsx`,
`URLFAQPage.tsx`, `FaqAppearancePage.tsx`, `DistributionChannelsPage.tsx`) were already
dark-first with glass-panel styling (`bg-white/5`, `bg-white/10 backdrop-blur`, `text-white`)
and set no `min-h-screen`/gradient background at all — they render correctly against the
shell regardless of `dark:` variant activation, because they never fight the shell's
background in the first place.

The report's "same pattern" framing was likely written from a broader `dark:` keyword grep
(these 5 files' *sub-components*, or the report author's mental model of "uses Tailwind dark
mode syntax somewhere") rather than each file's own root-level background class.

## Implications for Jengo

- The recommended structural fix (`darkMode: 'class'` + `class="dark"` on `<html>`) is correct
  regardless of exact scope, since it's a global, low-risk, additive change that makes any
  current or future `dark:` variant activate correctly — so getting the scope of "which files
  are currently broken" wrong doesn't block shipping the real fix.
- But do NOT skip individually verifying each named file before deciding what else needs
  restyling (fix option 2, "restyle the pages dark-first") — acting on the report's own file
  list without checking would mean touching 5 files that need no changes, inflating the diff
  and risking a real regression in already-correct code.
- After the structural fix lands, do a live-render pass (Playwright, or the browser) over every
  named page anyway — it costs little and catches the case where a file's OWN root looks fine
  on grep but a CHILD component still fights the shell.

## Connections to Existing Knowledge

- The verification technique used to actually render these pages headlessly (auth-gated SPA,
  no backend running) is the exact `route.fulfill` shape-mismatch gotcha already documented in
  [[a client-platform-backend-frontend-headless-verify-via-playwright-route-mock]] — confirmed
  here on a second, unrelated codebase (seo-god's React/Vite frontend, not a client-platform):
  a generic `fulfill(200, "{}")` for every unmatched `/api/*` call crashed the WHOLE page via an
  uncaught `.toLocaleString()` on `undefined` inside a header widget (`TokenBalance.tsx`) that
  has no per-component ErrorBoundary — not just the panel that made the call. Had to iteratively
  discover and shape-correct 3 specific endpoints (`/api/websites`, `/api/payment/packages`,
  `/api/payment/history`, `/api/tokens/balance`) before the real page content rendered instead
  of a "Connection Error" catch-all. That doc's actionable takeaway ("default every unmatched
  `/api/` route to `route.abort()`, never a generic `fulfill(200, '{}')`") would have avoided
  the iteration entirely — apply it FIRST next time instead of rediscovering it per-project.

## Actionable Takeaways

- When a bug report names N files/pages as sharing a defect pattern, grep/read each one's own
  root-level markup before restyling any of them — don't restyle-by-list.
- For headless Playwright verification of an auth-gated SPA with no backend running: mock
  `/api/auth/me` with a real user shape, set `localStorage.accessToken` via
  `context.add_init_script`, and `route.abort()` (not `fulfill(200, "{}")`) every other
  unmatched `/api/*` call by default — only `fulfill()` the specific endpoints the page under
  test actually needs, shaped to match what that call site's code expects.
