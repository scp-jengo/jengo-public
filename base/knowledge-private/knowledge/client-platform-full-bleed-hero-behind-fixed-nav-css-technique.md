---
title: a client-platform full-bleed hero behind fixed nav — CSS technique + headless verification
source: task 869egbegd (a client Insights, 2026-08-10/11) — category page hero redesign
type: pattern
date_integrated: 2026-08-11
tags: [a client-platform, css, full-bleed, wordpress, react-frontend, headless-verification, playwright]
relevance_to_jengo: reusable CSS pattern + verification recipe for any future "make this hero match the homepage" task on a client-platform, and the verification recipe generalizes to any CSS/layout-only change on a WP+React repo with no local DB.
---

# a client-platform full-bleed hero behind fixed nav — CSS technique + headless verification

## Core Claims

1. `.bi-nav` (the site header) is `position: fixed` globally on every page, and `<main class="bi-main">` (opened in `header.php`, skipped only on `is_front_page()`) carries `padding-top: 80px` to push ordinary page content below it.
2. The homepage hero (`.bi-hero-cinema`) achieves its "image extends behind the translucent-to-solid nav" full-bleed look with two CSS moves: `width: 100vw; margin-left: calc(50% - 50vw);` (edge-to-edge, ignoring any parent container padding) and `margin-top: calc(-1 * var(--bi-header-h, 80px));` (pulls the section up by the nav's own measured height, cancelling `.bi-main`'s 80px push-down). `--bi-header-h` is set at runtime in `header.php` from the nav's actual rendered height, so it already accounts for notch/safe-area insets — always reference it with a `, 80px` (or `, 64px` at the ≤640px breakpoint) fallback rather than hardcoding.
3. Any OTHER section wrapped in `.bi-main` (i.e. any non-homepage page) can adopt the exact same full-bleed-behind-nav look by copying those two CSS rules onto its own hero class — no JS, no `hero-cinema.css` coupling required, as long as the new hero doesn't need `.bi-hero-cinema`'s autoplay/frame-pool machinery.

## Key Concepts

- **Full-bleed-behind-nav technique**: the `width:100vw + margin-left:calc(50% - 50vw)` + `margin-top:calc(-1 * var(--bi-header-h, Npx))` pair, applicable to any section that is a direct child of `.bi-main` (or otherwise not nested in a max-width container) and wants edge-to-edge width with the fixed nav overlaying it transparently at the top.
- **Don't reuse `.bi-hero-cinema` as a class name for a second hero** — `main.js`'s `initHeroCinema()` does `document.querySelector('.bi-hero-cinema')` (first match, whole document) and expects a full frame-pool DOM shape (`.bi-hero-cinema__frame`, `data-hero-interval`, etc.). A second, differently-shaped section carrying that class would get force-initialized as a carousel and break. Give any new full-bleed hero its own class namespace instead (e.g. `bdb-cat-hero`); only add the `data-bi-react-owned` guard if the new hero genuinely gets its own autoplay wired up later.

## Architecture / Mechanism

Category page before this task: `.bdb-cat-hero` had `min-height: clamp(...)` but no full-bleed width/negative-margin — it rendered as a boxed section starting at the normal `.bi-main` padding-top offset, with a breadcrumb + 5-metric stat grid crammed inside it. Restyled to the pattern above (full-bleed width + `margin-top: calc(-1 * var(--bi-header-h, 80px))`, matching mobile override at `max-width:640px`), plus a grain-texture overlay (`.bi-hero-cinema__grain`'s SVG noise data-URI, copied verbatim) for branding consistency, while keeping its own `bdb-cat-hero__*` class namespace throughout (no `hero-cinema.css` edits, no `initHeroCinema()` involvement).

## Implications for Jengo

Any future "redesign X's hero to match the homepage" task on a client-platform should:
1. Copy the `100vw`/negative-margin/`--bi-header-h` trio onto the target hero's own class, not rename it to `.bi-hero-cinema`.
2. Check whether the target page's wrapping template actually renders inside `<main class="bi-main">` (i.e. is NOT `is_front_page()`) before assuming the 80px counter-margin is even needed — it is, for every non-homepage page.
3. If the source data only has ONE image (not a frame pool like `BiHomeHero.frames`), skip the autoplay/`data-bi-react-owned` machinery entirely — it's dead weight for a single-image hero and the task's own technical notes may only say "if the hero adopts autoplay", not "it must".

## Headless verification recipe (CSS/layout-only change, no local WP/DB)

For a pure CSS/markup restyle where the actual risk is layout/visual correctness (not JS behavior or data wiring), skip trying to stand up the full WordPress + React stack. Instead:
1. Hand-write a static HTML fixture containing the EXACT markup the restyled `.tsx`/`.php` template now emits (copy real classes/structure, don't invent shortcuts).
2. Copy the real theme CSS files (`main.css`, `nav.css`, `hero-cinema.css`, `a client-dashboard.css`, or whichever apply) into the same scratch directory, referenced via plain `<link>` tags — no build step, no bundler.
3. Serve the scratch directory with `python -m http.server <port>` and screenshot both the restyled page AND the reference component (e.g. the homepage hero) with a transient Playwright (`python -c "import playwright"` is usually already available on this host, see `headless-orchestration-no-browser-mcp-transient-playwright-install.md`) at both desktop and mobile viewports.
4. For any element gated by a JS-added class the vanilla script would normally add at runtime (e.g. `hero-cinema.css`'s `.is-js` class, which switches the crossfade from a `@keyframes` animation to a `.is-active`/opacity toggle) — add that class by hand in the fixture, or the screenshot can capture a mid-animation frame that looks broken even though the real page is fine.
5. Always `taskkill //F //PID <n>` the specific `http.server` PID when done (`netstat -ano | grep :<port>` → PID) — never a broad image-name kill on a shared host.

This produced a genuinely convincing side-by-side comparison (full-bleed image behind the nav, matching typography/CTA, correct Subcategories-first section order) without needing a WordPress install, a database, or a browser MCP tool.

## Connections to Existing Knowledge

- Extends the existing `headless-verify-vanilla-js-serverside-render-via-synthetic-fixture-plus-two-render-path-convention.md` (task 869egbcc1) synthetic-fixture pattern — that one verified JS *behavior* against real `main.js`; this one verifies pure CSS/layout with no JS at all.
- Related: `headless-verify-vite-scratch-entry-playwright-screenshot.md` (869egbvp5) uses a live Vite dev server + scratch entry point instead of a static fixture — prefer that approach when the change involves React state/hooks logic, not just markup/CSS; prefer the static-fixture approach here when the change is CSS/structure-only and a hand-authored fixture is faster to build and just as evidentiary.
- Related: `stale-comment-claiming-shared-content-locates-missing-wiring.md` — same general "reuse the existing hook/markup, don't invent new" discipline this task's technical notes explicitly called for (reuse `useCardSlider` + card-track markup, don't build a new slider).

## Actionable Takeaways

- When a task says "hero should match the homepage" on this repo, the concrete CSS is the two-rule full-bleed-behind-nav trick above — look it up in `hero-cinema.css` rather than re-deriving it from scratch.
- When multiple concurrent sessions are working PRs against the same `CategoryPage.tsx`/`taxonomy-bcc_category.php` (a very actively-touched pair of files on this repo), expect a `git merge origin/develop` conflict mid-session even when Step 0's initial PR search came back clean — re-check `gh pr list` right before finalizing (already covered by the PRE-FINALIZE guidance), and when a conflict does land, reconcile by combining both sides' intent (their new section + your reordering) rather than picking one wholesale.
