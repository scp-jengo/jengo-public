---
title: a client-platform BrandStyle.php runtime-injects design tokens over static CSS fallbacks
task: 869etva93
pr: 1292
---

# BrandStyle.php runtime overrides static CSS custom-property fallbacks — check before flagging a token as "wrong"

## Finding

`wordpress/theme/assets/css/main.css`'s `:root` block defines `--f-body: 'Inter',system-ui,sans-serif;`
— literally Inter, a sans-serif — right next to a comment claiming "Running text follows --f-body
(Tinos since the 30-08 notes)". Reading only the static CSS, this looks like a real, sitewide bug:
the token's own comment disagrees with its own value, and grepping the entire theme finds zero other
place that redefines `--f-body` to anything Tinos-shaped, and zero Google Fonts enqueue for Tinos in
`functions.php` (only Cormorant Garamond + Inter are loaded there).

This is a false alarm. `wordpress/plugins/a client-insights/includes/BrandStyle.php` generates its own
inline `<style>` block (default `font_body => 'Tinos'`, see `BrandStyle.php:61-63,219,248`) and its own
Google Fonts enqueue (`BrandStyle.php:185,194`) at runtime, injected into `<head>` AFTER the static
`main.css` `<link>`. That inline block's `--f-body:{$f_body}` declaration is what actually reaches the
browser on every real page load — the static `:root { --f-body: 'Inter'... }` in main.css is a
design-time/no-JS/no-plugin fallback only, never what a live visitor sees.

## Why this matters for review

Before flagging any `--f-*`/`--bi-*`/`--gold`/`--line`-shaped CSS custom property in this repo's static
`.css` files as stale, wrong, or contradicting a task's stated brand requirement, check
`BrandStyle.php` for a same-named key in its settings array / `font_stack()` output / inline `<style>`
builder — it is very likely the actual live source of truth, and the static file's value is a fallback
that intentionally lags behind or never matches. This is the same failure shape as the existing
`COMPILED-TWIN-FALSE-POSITIVE CHECK` (a source file vs. its compiled twin) but for a different
mechanism: a static CSS file's `:root` block vs. a PHP-generated inline override, not a build step.

## How this surfaced

Reviewing task 869etva93 (PR #1292, CTA restyle to `16px Tinos body`), the new CSS used
`font-family: var(--f-body, var(--f-label));` — correct, matching the sitewide convention used
everywhere else on the site for body copy. Before trusting that, I traced `--f-body`'s actual value in
`main.css` and found it said `'Inter'`, which looked like it would make the "Tinos body" requirement
fail live. Grepping `BrandStyle.php` (already known from PR #1287/`869etqyp2`'s file list as touching
this repo's central brand-token system) found the dynamic override and resolved the question — the PR
is correct, no defect exists. Caught before writing it into a ClickUp CHANGES REQUESTED comment.

See also [[a client-sharp-corners-869etva9z-pr1296-merged]] (a client-dashboard.css is public-facing, not
admin-only — same file family).
