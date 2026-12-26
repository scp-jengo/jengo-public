---
title: Vite dev server + Playwright direct-navigation to a nested route can throw a spurious React context error — use `vite preview` instead
source: JengoWork task 482 (Password Manager board), passwordmanager repo
type: discovery
date_integrated: 2026-08-30
tags: [playwright, vite, react-router, headless-verification, dev-server-artifact, false-negative]
relevance_to_jengo: closes a false-negative gap in the growing headless-Playwright-verification pattern library (CLAUDE.md's "Browser MCP / Playwright" bullet list) — a real, working React app can look completely broken under one specific, easy-to-reach-for verification setup
---

# Vite dev server + Playwright direct-navigation throws a spurious context error — use `vite preview`

## Core Claims

1. `playwright.goto("http://localhost:<vite-dev-port>/<nested-route>")` against a plain `vite`
   (dev-mode) server can throw `useAuth must be used within AuthProvider` (or any other
   `useContext`-guard error) on the FIRST paint of a component nested several levels inside a
   context provider — even though the provider tree in the actual source (`App.tsx` →
   `AuthProvider` → `AppRoutes` → `Login`) is completely correct and the exact same page works
   fine when reached via normal in-app client-side navigation (clicking a link from `/`).
2. The error is 100% reproducible on repeated `page.goto()`/`page.reload()` calls against the dev
   server (not a one-off timing flake — confirmed with a `wait_for_timeout` + `reload()` retry,
   still threw both times) — so it reads exactly like a real, deterministic app bug, not
   dev-server jitter.
3. Serving the SAME code as a production build (`vite build && vite preview`) and running the
   identical Playwright script against that instead makes the error disappear completely — full
   login → nav → CRUD flow passes clean, zero console errors. This isolates the cause to Vite's
   dev-mode module graph / React Fast Refresh runtime specifically, not the application code.
4. This is a genuine testing-tool gotcha, not (as far as this session determined) a bug worth
   filing against Vite/React Router themselves — but it is exactly the kind of result that looks
   like "the app is broken" to an agent that stops at the first error, when actually the
   verification harness itself is the false-negative source.

## Key Concepts

- **Dev-mode-only false negative**: a category distinct from every other entry in CLAUDE.md's
  Playwright pattern list (which are mostly about *reaching* a page headlessly at all — no
  browser MCP, no WordPress, no backend). This one is about a verification technique that DOES
  reach the page, but gets a wrong answer about whether it works, specifically because of *how*
  Vite dev mode wires up modules for hot-reload vs. how a production bundle wires the same
  modules statically.
- **Full-page-load vs. SPA-navigation asymmetry**: React Router's client-side `<Link>`/`navigate()`
  transitions never hit this — only a genuine full-page `document.location` load (which is what
  `page.goto()` always does) to a route several levels deep in the provider tree triggers it under
  dev mode. A verification script that always logs in via `/login` (a full-page load by
  necessity, since there's no session yet) is exactly the shape that reaches this trap.

## Architecture / Mechanism

Not fully root-caused this session (would need to bisect Vite's dev-server module transform
pipeline / React Fast Refresh's registration timing), but the reproducible facts point at Vite
dev mode's per-module ESM transform + HMR runtime initializing `createContext`-holding modules in
an order or timing that differs from a plain bundled production build — enough that on a *direct*
full-page load of a nested route, the consuming component's first render can observe the context
module before its provider ancestor has attached a value, throwing once, before self-healing on
any subsequent client-side interaction. React 18 `StrictMode` (present in this app's `main.tsx`)
plausibly contributes by double-invoking the initial render pass, but disabling it was not tested
this session — treat that as an open question, not a confirmed secondary cause.

## Implications for Jengo

- When a UI verification task needs Playwright to `goto()` straight to a nested/protected route
  (most login-gated apps), and you hit a `useX must be used within XProvider` error on first load
  that self-heals or never recurs once you're navigating client-side, do NOT conclude the app is
  broken — first retry against `npm run build && npx vite preview` instead of `npm run dev`
  before treating it as a real regression. This flips a **false "broken app" verification result**
  into a correct "app works, dev-server artifact" result, exactly the class of mistake the
  VERIFICATION GATE exists to prevent from going the other way (false positive) — this is the
  false-negative mirror image, and it's just as costly: it can send a fully-working feature back
  through a needless fix-and-reverify cycle.
- `vite preview` also happens to be a MORE faithful check of what ships to production than
  `vite dev` ever is (real minified bundle, real static asset hashing, no HMR runtime at all) — so
  preferring it for final verification is a strict improvement, not just a workaround for this one
  bug.
- Grant explicit clipboard permissions on the Playwright context
  (`browser.new_context(permissions=["clipboard-read", "clipboard-write"])`) before testing any
  "Copy to clipboard" button — headless Chromium denies `navigator.clipboard.writeText()` by
  default, and a component that `await`s the call with no `try/catch` (confirmed present in this
  app's `ApiKeys.tsx` `copyKey()`) silently never flips its "Copied!" state on denial, which
  again looks exactly like a real app bug (the button does nothing) rather than a missing test
  permission. This is also a minor real-world hardening gap worth a mental note for any future
  session touching that file: a user whose browser denies clipboard access (some corporate/locked-
  down browser policies do) gets a silently-no-op Copy button with no error shown either.

## Connections to Existing Knowledge

- Extends the `Browser MCP / Playwright` bullet list in `jengo-system-private/CLAUDE.md` — every
  existing bullet there is about *reaching* a page without a full stack; this is the first entry
  about a verification technique reaching the page but returning a wrong verdict.
- Sibling finding on the same task: confirms (6th occurrence) the "superseded fix" pattern already
  documented in `passwordmanager-apikey-scoping-regression-and-host-net8-gap-481.md` — see that
  doc's own 2026-08-30 update section for task 482's specific outcome.

## Actionable Takeaways

- Default to `vite build && vite preview` (not `vite dev`) for any Playwright verification pass
  that starts with a full-page `goto()` to a route nested inside a context provider tree.
- Always grant `clipboard-read`/`clipboard-write` permissions on the Playwright context before
  testing a copy-to-clipboard control.
- If a `useX must be used within XProvider` error appears only via `page.goto()` and never via a
  simulated in-app click-through, suspect the dev server before the app code.
