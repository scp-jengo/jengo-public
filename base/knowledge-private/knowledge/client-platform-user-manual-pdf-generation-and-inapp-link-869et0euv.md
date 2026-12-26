---
title: Generating a PDF from a docs markdown file with no wkhtmltopdf/weasyprint on host, then linking it from a Vite SPA sidebar
source: task 869et0euv (a client Insights, ClickUp), 2026-09-01
type: pattern
date_integrated: 2026-09-01
tags: [a client-platform, playwright, pdf-generation, vite, react-router, docs]
relevance_to_jengo: recurring shape of task — "ship a doc as a downloadable PDF, reachable from inside the live app" — with a host that has neither wkhtmltopdf nor weasyprint installed
---

# Generating a PDF from docs markdown, linked from a Vite React SPA sidebar

## Core Claims

1. This orchestration host has no `wkhtmltopdf`, no Chrome/Edge binary on PATH, and no
   `weasyprint`/`markdown` Python packages pre-installed — but it DOES have the `playwright`
   Python package with a cached Chromium already downloaded (`~/AppData/Local/ms-playwright`),
   per the existing `headless-orchestration-no-browser-mcp-transient-playwright-install.md`
   pattern. `pip install markdown` (pure-Python, no native deps) is a fast, safe way to get a
   real HTML renderer for the source `.md` file.
2. Playwright's `page.pdf(...)` (Chromium-only, works headless) produces a real, correctly
   paginated PDF from any HTML file loaded via `Path(...).resolve().as_uri()` — no server needed,
   `file://` URLs load local relative image paths (`screenshots/user-manual/*.png`) fine as long
   as the generated `.html` file sits in the same directory as those relative paths.
3. A Vite project's `public/` directory is copied verbatim into `dist/` at build time and served
   at the site root — dropping a PDF there (`backend/frontend/public/manual.pdf`) makes it
   reachable at `/manual.pdf` in production with zero routing code, confirmed by inspecting
   `dist/manual.pdf` after `npm run build` and by `vite preview` + `curl` returning
   `Content-Type: application/pdf`.
4. In a React Router `BrowserRouter` app whose `<Link>`-rendered sidebar items are also guarded by
   a document-level capture-phase click listener implementing an "unsaved changes, confirm before
   navigating" gate (a client-platform's own 869egpyaa fix), a plain `<a href="/manual.pdf"
   target="_blank" rel="noopener noreferrer">` (not a router `<Link>`) is the correct element for
   a static, non-SPA-route asset: React Router's own `<Link>` already special-cases
   `target !== '_self'` to let the browser handle it natively, AND the app's own guard listener
   explicitly skips interception when `anchor.target && anchor.target !== '_self'` — so a
   new-tab-opening anchor for a static file bypasses BOTH layers cleanly with no special-casing
   needed in the guard code itself.

## Key Concepts

- **`public/` vs `src/assets/` in Vite**: `public/` is for files that need a stable, predictable
  URL untouched by the bundler (no hashing, no import graph) — exactly the shape needed for
  "link to this exact path from anywhere," including a hand-written nav item.
- **Capture-phase click-listener nav guards**: apps that intercept every `<a>` click at
  `document` level to warn about unsaved changes (see a client-platform's App.jsx) already need to
  special-case `target="_blank"`/`http`/`mailto:` hrefs to avoid blocking legitimate escape
  hatches — a new external/static link should be built to fall into that existing allowlist
  rather than requiring a new one.

## Architecture / Mechanism

```
docs/USER_MANUAL.md
  → python-markdown (tables extension) → HTML fragment
  → wrapped in a small branded <style> template (Marcellus/Jost fonts, matches existing
    docs/*.html proposal decks in the repo) → docs/USER_MANUAL.html
  → Playwright chromium .pdf(format=A4, print_background=True) → docs/USER_MANUAL.pdf
  → copied to backend/frontend/public/manual.pdf
  → served at /manual.pdf by the built SPA
  → linked from App.jsx's navLinks array as {to: '/manual.pdf', external: true}, rendered
    as <a target="_blank"> instead of <Link> when link.external is true
```

Packaged as `scripts/generate-user-manual-pdf.py` in the a client-platform repo so a future edit
to the markdown source can regenerate both artifacts with one command — matching the repo's
existing convention of small one-off doc-generation scripts under `scripts/`.

## Implications for Jengo

- Before reaching for "docs-only, no code change" as an excuse to skip the VERIFICATION GATE on a
  documentation task, check whether the task actually asks for the doc to be *served* by the app
  (not just committed to the repo) — that turns it into a real frontend change with a real test
  surface (existing role-gating tests, a build, a served-asset curl check), all of which apply
  here exactly as they would to any other UI change.
- When a review comment asks for content to be "reachable from the app" (not just "in the repo"),
  the cheapest correct read is usually: a static asset in the SPA's `public/` folder + one new nav
  item, not a new backend endpoint or a CMS-style content model — check for an existing
  `public/` directory and existing sidebar nav array pattern before reaching for anything heavier.
- The existing `App.sidebarRoleMenu.test.jsx` pattern (assert a set of `ALWAYS_VISIBLE_PATHS`/
  `RESTRICTED_PATHS` regardless of role) generalizes cleanly to a non-route external link — just
  add its href to the relevant array; the test doesn't care whether the underlying element is a
  `<Link>` or a plain `<a>`, only that `getAllByRole('link')` returns its `href`.

## Connections to Existing Knowledge

- `headless-orchestration-no-browser-mcp-transient-playwright-install.md` — same "Python
  playwright + cached chromium is quietly already there" fact, here used for one-shot PDF
  rendering rather than page verification.
- The large a client-platform-specific "headless verify" catalog in
  `jengo-system-private/CLAUDE.md` (dozens of entries, e.g.
  `headless-verify-vite-scratch-entry-playwright-screenshot.md`) — this is the same family of
  "no live WordPress/backend needed, build a throwaway static/Vite harness and drive it with
  Playwright" technique, applied to production PDF generation instead of verification.

## Actionable Takeaways

- For any future "ship this doc as a PDF, link it from the app" task on a Vite-based frontend in
  this ecosystem: `pip install markdown` + Playwright chromium `page.pdf()` + `public/` folder
  drop-in is the fast, zero-new-dependency path — don't reach for `weasyprint`/`wkhtmltopdf`
  install attempts first, they aren't there and installing native deps costs more time than this
  route.
- When adding a static/external item to an existing role-gated `<Link>`-based nav array, prefer
  extending the array's own item shape with an `external`/similar flag over building a parallel
  list — keeps the existing role-gating tests naturally covering the new item for free.
