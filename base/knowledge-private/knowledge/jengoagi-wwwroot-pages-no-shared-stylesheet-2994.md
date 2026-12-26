---
title: jengo-agi wwwroot pages each have their own inline <style> block, no shared CSS
task: 2994
date: 2026-09-13
---

## Finding

jengo-agi's `wwwroot/` (the admin dashboard host) has 5 top-level HTML pages:
`index.html` (main dashboard), `status.html`, `daily-summary.html`, `task-outcomes.html`,
`test-results.html`. None of them `<link>` a shared stylesheet — each has its own inline
`<style>` block in the `<head>`. There is no common CSS file to check or edit.

Confirmed concretely on task 2994 (scrollbars too small/hard to grab): `index.html` overrides
scrollbars sitewide via `::-webkit-scrollbar{width:5px;height:5px}` etc. (lines 16-19), but
this rule lives ONLY in `index.html`'s own `<style>` block. The other four pages have zero
scrollbar CSS and fall back to the browser's default (wider, more visible) scrollbar — so they
were never actually affected by the reported bug, even though a naive read might assume "the
dashboard" means all 5 pages uniformly.

## Why this matters

Any future jengo-agi UI/styling ticket that names "the dashboard" without specifying a page
needs to be checked per-file, not assumed sitewide — a fix applied to `index.html` alone will
NOT propagate to the other four pages, and a bug reproduced on `index.html` may not exist on
the others at all (or vice versa). Don't grep only `index.html` and assume the result covers
"the dashboard" as a whole; grep all 5 files for the CSS/markup in question.

## How to apply

Before scoping any jengo-agi wwwroot UI fix: `grep -n "<style>" wwwroot/*.html` to confirm which
pages are actually affected, and state explicitly in the refined spec which pages are in/out of
scope (as done in task 2994's Technical notes section).
