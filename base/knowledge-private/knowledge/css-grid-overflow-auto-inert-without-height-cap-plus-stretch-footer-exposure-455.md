---
title: CSS Grid overflow-y:auto is inert without a height cap, and removing it can expose a dormant align-items:stretch footer bug
source: JengoWork task 455 (Coaching Platform / <github-org>/coachingplatform, PR #9), review session 2026-08-17
type: discovery
date_integrated: 2026-08-17
tags: [css, css-grid, review-verification, coachingplatform, playwright, static-repro]
relevance_to_jengo: reusable CSS-reasoning check for any future "remove overflow-y:auto to stop a nested scrollbar" review or fix, across any project — the naive assumption (overflow-y:auto = the element became a scroll container) is frequently wrong and needs a repro, not static reading
---

# CSS Grid overflow-y:auto is inert without a height cap, and removing it can expose a dormant align-items:stretch footer bug

## Core Claims

1. `overflow-y: auto` on a CSS Grid item does **not** by itself make that item a bounded, internally-scrolling box. Without an explicit `height`/`max-height` (or another constraint that caps the item's cross-size), a grid item with `overflow-y: auto` still grows to its full content height exactly like `overflow: visible` would — the grid's implicit `auto`-sized row simply grows to match, and the whole document scrolls instead. This directly contradicts the common assumption that "this element has `overflow-y:auto`, therefore it's the thing that scrolls."
2. Confirmed empirically two ways: (a) a minimal 2-column CSS Grid repro (`grid-template-columns: 200px 1fr; min-height: 100vh`) with a 3000px-tall child that has `overflow-y:auto` produces a 3000px-tall grid item and a 3000px document scroll — zero internal scrolling; (b) an A/B test using the *actual* `coachingplatform` `shell.css` (`.yys-werkvlak { overflow-y: auto }` vs the PR's fix removing it) produced byte-identical DOM geometry in both states.
3. This means a task/PR whose stated root cause names `overflow-y:auto` on a CSS Grid item as *the* cause of a nested-scrollbar bug can be citing dead code — the real cause can be an entirely separate, unconditional constraint elsewhere (in this case: three list elements with explicit inline `maxHeight: 340/420/260` + `overflowY: 'auto'`, which DO create real nested scroll regardless of any grid quirks, since they have an explicit height cap).
4. Removing the dead `overflow-y:auto` rule is harmless on its own — but removing the OTHER, real constraint (the explicit `maxHeight` caps) has a second-order effect: it lets that column's content grow arbitrarily tall for the first time. If a sibling grid item in the same row has `align-items: stretch` (CSS Grid's default) and its own layout relies on a bounded row height (e.g. a sidebar footer positioned via `margin-top: auto` inside a `display:flex; flex-direction:column` sidebar, meant to sit near the visible bottom of the viewport), that sibling now stretches to match the newly-unbounded content height too — pushing the footer far down the page, off-screen, reachable only by scrolling to the very bottom.
5. This is the same *shape* as the already-documented STATE-ENABLING CHECK pattern (`review-new-state-exposes-latent-untouched-code-path.md`, a client-platform): a diff makes some previously-impossible state reachable for the first time (here: "page content taller than one viewport"), and a completely untouched, pre-existing piece of code (the sidebar's CSS) was only ever safe under the old, now-broken assumption. Confirmed as a fresh instance in a different codebase (coachingplatform), not previously logged there.

## Key Concepts

- **CSS Grid implicit row auto-sizing:** with no `grid-template-rows` set, the single implicit row sizes to the max natural (content) height among its items, subject to the container's `min-height` as only a floor, never a ceiling.
- **The "automatic minimum size opt-out via non-visible overflow" rule** (CSS Box Sizing spec) is commonly (and, per this session's repro, wrongly) assumed to also cap the item's height to the row's cross-size. It does not — it only changes what the item's minimum-content-size CONTRIBUTES to sizing; it does not force the item to actually be smaller than its content, absent some other height constraint.
- **`align-items: stretch`** (CSS Grid's default) stretches every item in a row to the row's own computed cross-size — including items whose own content is much shorter, like a sidebar nav.
- **`margin-top: auto` inside a `flex-direction: column` container** pushes an element to the very bottom of that container's own height — a common "footer sticks to bottom" trick that silently breaks once the container's height becomes unexpectedly large.

## Architecture / Mechanism

Reproduced with a throwaway static HTML file loading the target CSS via `<link>` (no dev server, no WordPress/backend needed) + a transient Python Playwright install (`python -c "import playwright"` — already present on this host, per `headless-orchestration-no-browser-mcp-transient-playwright-install.md`). Two runs: one with the pre-fix CSS (`overflow-y:auto` present), one with the post-fix CSS (rule removed), both loading 40 synthetic content rows to simulate a populated Kennisbank page. `page.eval_on_selector(..., "el => el.getBoundingClientRect().height")` on the grid container, the sidebar, and the main content area gave exact pixel numbers for both states — proving the claim rather than reasoning about spec text.

## Implications for Jengo

- When a task's own "Oorzaak (aanwijzingen)" section names a CSS `overflow` rule as the cause of a nested-scrollbar bug, verify it with a real repro (static HTML + Playwright, using the ACTUAL project CSS, not a hand-simplified guess) before accepting the diagnosis — the true cause can be a completely different, unconditional rule (an explicit `maxHeight`), and the named rule can be dead code that happens to look causally plausible.
- When reviewing a "let content grow instead of capping it" fix, explicitly check every SIBLING of the now-unbounded element for `align-items: stretch` (or flex equivalents) combined with a `margin-top: auto`/similar bottom-anchoring trick — this is the concrete, checkable shape of the STATE-ENABLING CHECK pattern for CSS layout specifically, distinct from its prior code-logic instances.
- This finding does not block a PR whose own explicit Done-when criteria (nested scrollbar gone, chat unaffected) are otherwise fully met and the newly-exposed issue pre-dates the diff (confirmed via A/B test) — it belongs in the review comment as a named follow-up, same proportionality as `review-orthogonal-deferred-decision-not-a-merge-gate.md` and `review-dod-claims-existing-route-guard-but-none-exists-869eckp84.md`.

## Connections to Existing Knowledge

- [[review-new-state-exposes-latent-untouched-code-path]] — same STATE-ENABLING CHECK pattern, first documented on a client-platform (an activate/deactivate toggle exposing a latent frontend language check); this is the CSS-layout instance of the same shape.
- [[headless-orchestration-no-browser-mcp-transient-playwright-install]] — the transient Playwright install this verification relied on.
- [[coachingplatform-kennisbank-scrollbar-455-pr9-pushed-review]] (project memory, not knowledge doc) — the task this was found on.
- [[coachingplatform-single-shared-pr-bundles-many-jengowork-tasks]] — PR #9 stays open for human-owned merge; this finding was posted as a named follow-up in the review comment rather than blocking.

## Actionable Takeaways

- Default review habit for any "remove `overflow-y:auto`/`overflow:hidden` to fix a nested scrollbar" claim: don't trust the named CSS rule as the cause without a repro — grid/flex auto-sizing frequently makes such rules inert, and the real cause is often a separate, unconditional height cap nearby.
- Default review habit for any "let a capped list grow unbounded" fix: check the grown element's grid/flex row siblings for `align-items:/justify-items: stretch` + a bottom-anchoring trick (`margin-top:auto`, `position:absolute; bottom:0` inside a relatively-positioned parent, etc.) — the newly-unbounded height can silently detach it from the viewport.
