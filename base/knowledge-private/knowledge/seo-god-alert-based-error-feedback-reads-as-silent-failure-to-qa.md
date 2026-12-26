---
title: "seo-god's native alert() error handling reads as \"silent failure\" to QA — and it's not isolated to one page"
source: JengoWork task 350 (Google Search Console Integration with Rank Tracking), 2026-08-26
type: discovery
date_integrated: 2026-08-26
tags: [seo-god, qa, frontend, alert, error-handling, react, playwright]
relevance_to_jengo: recurring QA complaint pattern across a whole codebase, catchable before implementing a fix
---

# seo-god's native `alert()` error handling reads as "silent failure" to QA

## Core Claims

1. A 2026-08-26 live QA round on `/search-console` reported: "the Connect button gives
   zero user feedback on the 503 (silent failure)." The code already had a `try/catch`
   around the connect call with `alert(message || 'Failed to start Google authentication')`
   — not literally zero handling.
2. `alert()` is a real signal to a live, attentive human clicking through manually, but it
   is effectively invisible to anyone reviewing screenshots or an automated/headless
   Playwright pass: native browser dialogs don't render into a page screenshot the normal
   way, and a test harness with no `page.on('dialog', ...)` handler either hangs or
   auto-dismisses with no visual trace.
3. This is not a one-page problem: `grep -rl "alert(" frontend/src/pages/` in seo-god
   returns 22 files. Every one of those pages has the same latent "QA calls it silent
   failure" exposure the moment someone tests its error paths the same way.

## Key Concepts

- **Alert-as-feedback anti-pattern**: using `window.alert()` as the sole error-surfacing
  mechanism for an async action (OAuth connect, a form submit, a save). Functionally
  correct for a human but structurally invisible to automated verification.
- **Observability vs functional bug** (see `a client-platform` sibling pattern, item (d) in
  the TODO-task prompt: ITERATIVE-TESTING-FAILED OBSERVABILITY CHECK) — the underlying
  action can be entirely correct; what QA is actually flagging is that they can't *see*
  the result.

## Implications for Jengo

- When a QA comment says "no feedback" / "silent failure" on a button that catches its own
  errors, don't assume the code has zero error handling — read the actual catch block
  first. If it already alerts but the report still calls it silent, the fix is almost
  always: replace `alert()` with a DOM-rendered banner/toast, not "add error handling"
  from scratch.
- Before shipping a similar fix on any OTHER `seo-god` page, check whether that page is
  also in the 22-file `alert(` list — the same QA complaint will very likely recur there
  independently, since nothing currently prevents new pages from copying the pattern.
- This generalizes beyond seo-god: any React/Vue/etc. codebase using native `alert()`/
  `confirm()` for user-facing error/success feedback has this exact QA blind spot.

## Connections to Existing Knowledge

- `headless-orchestration-no-browser-mcp-transient-playwright-install.md` — automated
  verification limits in this orchestration setup generally.
- `iterative-testing-failed-observability-check` pattern in the TODO-task prompt itself
  (item d) — same "the code works, the UI doesn't show it" root shape, different cause
  (missing display field vs. an invisible native dialog).

## Actionable Takeaways

- When reviewing/fixing a "silent failure" QA report, grep the actual error path before
  concluding new error-handling logic is needed — it may already exist and just be
  rendered somewhere QA/screenshots can't see (native dialogs, `console.error`-only,
  off-screen toasts).
- Consider filing a follow-up backlog task to sweep seo-god's other 21 `alert()`-using
  pages once one gets flagged again — a shared `<ErrorBanner>`/toast component amortizes
  the fix instead of re-solving it per-page each time QA happens to click that specific
  button.
