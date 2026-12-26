---
title: JengoMail (and similar per-user-server-side-preference apps) — Playwright verification runs share state across script invocations, and one nav label ("Mail") is a false-negative trap
source: task 3232 (JengoWork board 37), 2026-09-17
type: discovery
date_integrated: 2026-09-17
tags: [jengomail, playwright, verification, i18n, false-negative]
relevance_to_jengo: applies to any app storing a user preference server-side (not browser
  localStorage) whenever a review/verification session runs more than one Playwright script
  against the same dev-bypass user in the same or a later session
---

# Server-side per-user preference persists across independent Playwright script runs

## Core Claim

JengoMail's language preference (task 3232/3215's per-user scoping convention: `Setting` table,
keyed `Language:{ownerEmail}`) is deliberately **not** browser-local — it survives a fresh
`playwright.chromium.launch()` + fresh `BrowserContext`, because nothing about the preference
lives in cookies/localStorage; it's keyed to the signed-in user's email server-side. Running two
independent verification scripts back-to-back against the same dev-bypass user (`Auth:DevUser` /
`/api/auth/login?returnUrl=/`) means the SECOND script's "before" state already reflects
whatever the FIRST script last set it to — a brand-new browser context is not a reset.

This produced a real false-negative moment during PR #38's review: a first script switched the
dev user to English and (correctly) observed the change. A second, separate script re-logged in
and checked `button.nav` labels "before" any interaction — they were already in English, and
remained English after clicking the EN item again (no-op, since it was already EN). Comparing
"before" and "after" in that second run showed **zero difference**, which reads exactly like a
broken feature, until you realize "before" was never actually the default state.

## Compounding trap: `button.nav`'s first label is "Mail" in both languages

JengoMail's nav bar order is `Mail, AI chat/AI-chat, Proposals/Voorstellen, ...`. The literal
string `"Mail"` is identical in `en.ts` and `nl.ts` (it's a loanword). A verification script that
only checks `page.locator("button.nav").first.inner_text()` — the natural, simplest DOM query to
reach for — will show "Mail" → "Mail" across a language switch and look like nothing happened,
even on a fully-working implementation. Must check a LATER nav button (`AI chat`/`AI-chat`,
`Proposals`/`Voorstellen`) or the whole list (`.all_inner_texts()`) to get a signal.

## Actionable Takeaway

When verifying an i18n/preference toggle with Playwright against a persisted-server-side value:
1. Don't trust a single nav/label pick — grab ALL comparable text nodes
  (`page.locator(sel).all_inner_texts()`) so at least one is guaranteed to differ, rather than
  gambling on the first element happening to be a cognate/loanword.
2. If running more than one script against the same dev-bypass identity in one session, either
   explicitly set the preference to a KNOWN starting value at the top of each script (don't infer
   "before" state), or treat "before" as "whatever the last script left it at" and assert both
   directions (switch A→B, then B→A) rather than a single one-way comparison.
3. This generalizes beyond JengoMail: any app that persists a per-user setting server-side rather
   than in browser storage will show this same cross-script state bleed under repeated Playwright
   verification runs in the same review session.

## Connections
- [[jengomail-dev-auth-bypass-login-plus-direct-db-account-seed-for-local-verification]] — the
  `/api/auth/login?returnUrl=/` dev-bypass mechanic this verification relied on.
- [[jengomail-ownership-column-migration-sibling-merge-gaps-3215]] — the per-user `Setting`
  table scoping convention (`Language:{ownerEmail}`) this preference follows.
