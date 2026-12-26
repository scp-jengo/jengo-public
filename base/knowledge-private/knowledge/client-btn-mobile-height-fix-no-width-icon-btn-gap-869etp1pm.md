---
title: a client-platform's global .btn mobile touch-target fix patches height only, not width — .icon-btn is the width-safe class
task: 869etp1pm
date: 2026-09-01
repo: a client-platform
---

## Finding

`wordpress/theme` isn't the only place a client-platform patches mobile touch targets — the
React frontend (`backend/frontend`) has its own global CSS safety net in `index.css`:

```css
@media (max-width: 640px) { .btn { min-height: 44px; } }   /* index.css:679-696 */
@media (max-width: 640px) { .icon-btn { width: 2.75rem; height: 2.75rem; } }  /* index.css:697 */
```

These are **two separate rules on two separate classes**. `.btn` only forces `min-height` —
it says nothing about width. `.icon-btn` is the one that fixes *both* dimensions to 44px
(2.75rem). A button that carries `.btn` but not `.icon-btn` looks "already mobile-safe" to
any check that only measures height (or that just greps for the `.btn` class and assumes
the touch-target fix applies) — but stays whatever narrow width its own utility classes give
it.

Confirmed case: `backend/frontend/src/components/chat/ChatComposer.jsx:167-176`, the
remove-attached-file "×" button, uses raw Tailwind `h-6 w-6` (24×24px) plus `.btn`. The `.btn`
mobile rule bumps its rendered height to 44px, but width stays ~24px — a touch target that's
tall enough and too narrow, which is easy to miss because the button *does* visibly grow on
a phone (just in the wrong dimension only).

## Why this matters

Any future mobile-touch-target audit or fix in this React frontend should check which class
(`.btn` vs `.icon-btn`) an icon-only button actually carries, not just whether *some*
mobile-safety CSS exists for it. `.btn` alone is not sufficient evidence of a safe touch
target for a small icon button — only `.icon-btn` (or an equivalent explicit min-width rule)
is.

## How this was found

Refinement-phase static investigation (Explore agent, no browser) on a backlog ticket asking
to close out 4 previously-unchecked mobile-layout audit areas. Because sizing here is fully
resolved by Tailwind utility classes + plain CSS (no CSS-in-JS, no runtime-computed styles),
static source reading was sufficient to reach a concrete, confirmed, file:line-cited bug —
no browser/Playwright pass was needed to find it. The other 3 areas in the same ticket
(Contact form, About page, Propose PHP path) were also fully resolved statically because they
share the same CSS-class-driven sizing model; only one secondary item (About page's 8-item
timeline staying 3-column at all widths) was flagged as genuinely needing a human visual
glance, since "does 3 narrow columns look cramped" isn't answerable from source alone.

## Reuse

When a a client-platform mobile-layout ticket's risk area is Tailwind-classed React (not
CSS-in-JS, not server-rendered PHP-only), default to static Explore-agent investigation
before reaching for a browser — it's usually conclusive. Reserve the browser/Playwright pass
for the genuinely subjective "does it look cramped/wrong" questions a class/rule audit can't
answer.
