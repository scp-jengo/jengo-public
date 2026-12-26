---
title: A purely client-side SPA feature (toggle, localStorage) is Playwright-verifiable via a bare `vite dev`, with zero backend running, when the page's data-fetching gracefully degrades
source: task 918 (coachingplatform, TTS read-aloud toggle)
type: discovery
date_integrated: 2026-08-29
tags: [testing, playwright, headless-verification, spa, react, vite, no-backend]
relevance_to_jengo: extends the existing "headless orchestration, no live backend/browser MCP" verification pattern family already catalogued in jengo-system-private/CLAUDE.md
---

# A bare `vite dev` (no backend) is enough to Playwright-verify a client-only feature, when the page tolerates fetch failure

## Core Claims

1. Many React SPAs wrap their initial data-fetch in `try { ... } catch { /* silent */ }` (or an
   equivalent `.catch(() => {})`), so the component still renders in its default/empty state when
   the backend it calls is completely absent — not just slow or erroring with a handled message,
   genuinely unreachable (connection refused).
2. When the feature under test does not itself depend on that fetched data (a UI toggle, ARIA
   state, localStorage persistence, a CSS class change), the component's default-state render is
   sufficient to prove the feature works — no backend, no seeded database, no auth flow needed at
   all.
3. This is cheaper and more honest than either (a) skipping the browser check entirely because
   "no backend is running" or (b) standing up the full stack (DB + API + auth) just to reach a
   page whose relevant behavior never touches that stack.

## Key Concepts

- **Graceful-degradation fetch**: a top-level `useEffect` data-load wrapped in a catch that leaves
  state at its initial value rather than throwing/crashing the render. Common in "branding"/
  "settings" providers that decorate a page but aren't required for it to mount.
- **Client-only feature surface**: behavior fully implemented in the browser — React state,
  `localStorage`, Web APIs (here: `speechSynthesis`) — with no server round-trip in its own code
  path, even if it lives inside a component that ALSO happens to make unrelated server calls.

## Architecture / Mechanism

1. Identify the target component's actual data dependency: does the feature under test read from
   fetched server state, or only from local component state / Web APIs / `localStorage`?
2. If purely local: `npm run dev` (or `vite --port <free-port>`) with **no backend process running
   at all**. Confirm the dev server itself boots (some SPAs mount at a sub-path, e.g. `/coaching/`,
   not `/` — check `vite.config.js`'s `base` or the dev-server console output, don't assume root).
3. Transient Playwright (Python `playwright` package, already installed on this host — see the
   existing headless-orchestration pattern) drives the page exactly as a real browser would:
   locate the control by its rendered selector/ARIA attributes, interact, assert on DOM state and
   `page.evaluate(() => localStorage.getItem(...))`, reload to prove persistence, watch
   `page.on("pageerror", ...)` for zero uncaught exceptions.
4. This does NOT prove the server round-trip half of the feature (e.g. actually receiving and
   speaking an AI chat answer) — say so explicitly. It proves the toggle/persistence/ARIA
   contract, which is often the part most at risk of a silent regression (event wiring, stale
   closures, `useEffect` cleanup) and the part a build (`tsc`) cannot catch.

## Implications for Jengo

- Before reaching for a full local-stack spin-up (DB seed, auth, real API key) to verify a UI
  change, check whether the specific behavior under test is client-only. If so, a bare dev server
  is sufficient and much cheaper — no DB/auth setup, no port-conflict risk with a sibling
  session's backend, no PID to track down and kill afterward beyond the dev server itself.
- Still state plainly in the verification evidence which half was and wasn't covered (here: toggle
  UI + persistence confirmed live; actual spoken audio and iOS Safari voice availability were not
  — that gap matches what the task's own "How to test" section already called out as needing a
  real device).

## Connections to Existing Knowledge

- Sibling pattern in the same family, already in `jengo-system-private/CLAUDE.md`'s
  "Browser MCP / Playwright" bullet list:
  [[headless-orchestration-no-browser-mcp-transient-playwright-install]] (installing Playwright
  itself when no MCP browser tool is available) and
  [[headless-verify-json-contract-via-seeded-throwaway-db-instead-of-browser]] (the inverse case —
  a JSON-contract UI change that needs backend data but not a browser). This entry is the
  complementary case: needs a browser, does not need a backend.

## Actionable Takeaways

- Before standing up a full backend for a UI-only Playwright check, grep the target page's
  top-level data-fetch for a swallowed catch — if present, a bare `vite dev`/`npm start` is a
  legitimate, honest verification target for any feature that doesn't read that fetched data.
