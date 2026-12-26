---
title: Verifying a pure-CSS opacity/contrast fix via a local before/after file:// harness (no deploy)
source: task 869ekrcuf (a client Insights, 2026-08-19) — "Set static text elements to full opacity across the WordPress theme"
type: pattern
date_integrated: 2026-08-19
tags: [headless-verification, css, playwright, git-show, no-deploy]
relevance_to_jengo: extends the existing "headless orchestration, no browser MCP" verification cluster in jengo-system-private/CLAUDE.md with a variant specific to a REMOVE-a-declaration change (opacity/alpha-color), where the interesting evidence is the visual DELTA, not just that the after-state renders.
---

# Verifying a pure-CSS opacity/contrast fix via a local before/after file:// harness

## Core Claims
1. A task that removes/changes `opacity`/alpha-color CSS declarations across many selectors in a WordPress theme's plain, PHP-`wp_enqueue_style`'d CSS files (not part of any Vite/webpack bundle) can be visually verified without deploying to any live server and without a local WordPress install.
2. The evidence that actually matters for this class of fix is the CONTRAST between before and after, not just "the after state looks fine in isolation" — a static screenshot of only the fixed CSS can't prove the fix did anything.
3. `git show <base-ref>:<path>` reconstructs the pre-fix CSS file content on disk with zero network/deploy dependency, giving a genuine "before" asset to screenshot against.
4. Orchestration deploy rules ("never rebuild/redeploy without explicit permission") make this the ONLY viable real-browser verification path for CSS-only fixes on a repo without a locally-runnable dev server for the theme's static assets.

## Key Concepts
- **Static-asset CSS vs. bundled CSS**: some WordPress themes enqueue plain CSS files directly via PHP (`wp_enqueue_style(..., filemtime(...))`), completely separate from any Vite/React bundle in the same repo. Before assuming a task's "run the build" DoD item applies, check whether the edited files are actually imported by the bundle's entry points (`grep -rn "\.css" src/main.tsx`) — if not, the build succeeding is necessary-but-irrelevant verification, and forcing a `dist/manifest` commit for it is pure noise (confirmed: rebuilding produced a content-hash-only diff on an untouched bundle, purely from a fresh unpinned `npm install`, not from the CSS edit — reverted rather than committed).
- **file:// harness**: a throwaway static HTML file with `<link rel="stylesheet" href="file:///…/theme/assets/css/whatever.css">` plus a handful of `<div class="the-real-class-name">sample text</div>` elements matching the real markup shape, loaded directly in Playwright via `page.goto("file://…")`. No server process needed.

## Architecture / Mechanism
1. Identify the CSS files actually enqueued for the affected page (`grep -rn "assets/css/whatever.css" wordpress/theme/*.php`) to confirm they're static, not bundled.
2. Build a minimal HTML fixture reproducing just the classes under test, with the real `:root`-level CSS custom properties the file depends on stubbed at the top (`--gold`, `--fg-hsl`, etc. — read from the real `:root` block, don't guess values).
3. Screenshot #1: fixture pointed at `git show origin/<base>:<path>` output written to a scratch file — this is the "before" state, pre-fix.
4. Screenshot #2: same fixture, pointed at the actual edited file in the worktree — "after".
5. Compare visually. A convincing before/after pair (faded → solid, in the exact same layout) is real evidence a static "after-only" screenshot cannot provide.
6. Delete every scratch file (`C:/temp/*_<taskId>.html`, `.png`, the `git show`-extracted "before" CSS copy) before finishing — none of this belongs in the PR diff.

## Implications for Jengo
- For opacity/contrast/color-only CSS tasks, don't skip the VERIFICATION GATE's "real browser check" requirement just because there's no reachable live/deployed instance — reconstruct the "before" locally via `git show` and do a same-harness A/B screenshot instead of settling for `feedback` status with "couldn't verify visually."
- When a task's own DoD includes a generic "npm run build succeeds, dist/manifest committed" line, verify it actually applies (grep the bundle's entry points for an import of the edited files) before treating an unrelated hash-only dist diff as something to commit — environment-drift noise from an unpinned `npm install` is not evidence of anything and pollutes the PR.
- When a task's own selector/line-number list was authored against an earlier repo state, resolve drifted entries by selector NAME plus the task's own Done-when prose (e.g. "stat labels... render full opacity" pointed to `.bi-shapes__era` when the cited line number 10919 had drifted to sit inside an unrelated block, and `.bi-shapes__label` doesn't exist as a class at all) rather than either skipping the entry or guessing blindly.

## Connections to Existing Knowledge
- Extends `jengo-knowledge-private/knowledge/headless-orchestration-no-browser-mcp-transient-playwright-install.md` (the base transient-Playwright pattern) and the "pure CSS/SVG-only visual change" bullet already in `jengo-system-private/CLAUDE.md` (task 869ehpfc5-adjacent) which uses the same `file://` `<link>` technique but only for a single-state render, not an explicit before/after diff.
- Sibling to `headless-verify-vanilla-js-serverside-render-via-synthetic-fixture-plus-two-render-path-convention.md` (a client-platform's two-render-owner pattern) — same repo family, same fixture-construction discipline (copy real classes, don't invent markup).

## Actionable Takeaways
- Add this as a CLAUDE.md bullet in the Agentic Debugger & Testing verification cluster (done — see `jengo-system-private/CLAUDE.md`).
- Reuse this exact recipe for any future "reduce visual noise / fix faded text / fix low contrast" ticket on a WordPress theme with statically-enqueued CSS.
