---
title: a client Insights bdb- shared-utility rename — literal DoD vs. touching shared infra (869etva93)
task: 869etva93
repo: a client-platform
date: 2026-09-02
---

# Problem

a client Insights is mid-migration from a legacy `bdb-*` class prefix to `bi-*`
brand tokens, component by component. A task's Done-when can read literally
"no bdb- classes remain for this component" — but many `bdb-*` classes on a
given component (`bdb-btn`, `bdb-wrap`, `bdb-btn--gold`, etc.) are actually
**shared utility hooks** consumed by many OTHER components on the same page
(sidebar links, a timeline CTA, a payment modal, other sections' width
wrappers). A PR can already deliver the fully correct VISUAL result (colors,
sizing, spec compliance) while still literally failing the DoD wording,
because it deliberately kept the shared class as a styling hook rather than
minting a new one — this is exactly what happened on the merged predecessor
PR #1292 here, and QA (a human tester) correctly caught the literal gap in a
testing round even though the feature "worked".

# Two wrong fixes

1. **Global rename**: renaming `.bdb-btn` → `.bi-btn` (or similar) sitewide
   to close the gap for one component touches every other consumer of that
   shared class, wildly out of scope for a narrow follow-up task and a huge
   diff to review.
2. **Duplicate values**: copy-pasting the shared class's CSS declarations
   into a new component-scoped class risks drift — the values live in two
   places now, and a future edit to the shared class silently stops applying
   to this component.

# The pattern that worked

For a class that is genuinely **generic layout infrastructure** shared
site-wide (here: `.bdb-wrap`, a max-width/padding container used by many
unrelated sections) — don't touch the component's markup's use of the
utility's *behavior*, only its *name*. Extend the shared selector to also
match a new, component-scoped class name (comma-joined selector list, at
every breakpoint the original rule exists at):

```css
/* was: .bdb-wrap { max-width: 1440px; ... } */
.bdb-wrap,
.bi-ch-cta-bottom {
    max-width: 1440px;
    margin: 0 auto;
    padding: 0 2rem 4rem;
}
```

Then simply remove the old class name from that one component's markup.
Zero duplication, zero visual regression risk, and the component's DOM is
now `bdb-`-free.

For a class that is a **reusable primitive with real per-consumer
variation** (here: `.bdb-btn` + several modifier classes, whose final look
for THIS component was already assembled from 3 separate cascading
selectors across `main.css`, `brand-home.css`, and a component-scoped
override block in `a client-dashboard.css`) — the cleaner move is to give the
component its OWN fully self-contained primitive class (`.bi-ch-cta__btn`)
whose declarations are the byte-for-byte union of every rule that used to
apply to it, then drop the old class entirely. This trades a few duplicated
CSS lines for full decoupling from the shared hook (no more silent effect
from a random future edit to `.bdb-btn` elsewhere breaking this component,
and vice versa) — appropriate because buttons are exactly the kind of
element likely to keep getting per-component treatment tweaks over time,
unlike a plain width wrapper.

Rule of thumb: **shared layout primitives → extend the selector to alias
the new name in place (no duplication); shared but per-consumer-varying
primitives (buttons, badges) → fork into a component-owned, byte-identical
primitive and drop the shared class.**

# Why the merged PR left this gap in the first place

PR #1292's own CSS comment explained the original reasoning: "the site has
no generic standalone button class... instead of minting a new global
class, they applied the tokens to the existing `.bdb-btn` children". That
reasoning is sound for *avoiding scope creep into a sitewide button system*,
but it silently traded away the literal "no bdb- classes remain" wording.
When a task's Done-when explicitly says "no `bdb-` classes remain", that
wins over "minimal diff" — verify by grepping the rendered markup for the
literal string, not just checking the computed style/screenshot.

# Verification approach used (no live WP/DB stack needed)

Built a static HTML harness that `<link>`s the ACTUAL `main.css` +
`a client-dashboard.css` files and inlines the fixed component markup
verbatim, then drove it with Python's `playwright` (already installed on
this host, see
[[headless-orchestration-no-browser-mcp-transient-playwright-install]]) to:
1. `querySelectorAll('[class*="bdb-"]')` inside the component root → assert 0.
2. Read `getComputedStyle()` on each button → assert the filled-gold vs.
   outline treatment matches the already-approved look.
3. Screenshot for a human-readable visual sanity check.

This is a reusable trick for any narrow CSS/markup rename on this repo
where standing up the full WordPress+DB stack would be disproportionate to
the change: the harness only needs the two real CSS files and static markup,
no PHP/React runtime.

# Reuse

a client Insights has many more `bdb-*` classes still present across the
codebase (sidebar link buttons, `.bdb-ch-timeline__gap-cta`, the payment
modal's own `bdb-payment-modal__*` classes, `.bdb-ch-content` wrapper,
etc.) — expect more of these narrow "no bdb- classes remain" follow-up
tasks. Apply the same shared-vs-owned-primitive triage before touching CSS.
