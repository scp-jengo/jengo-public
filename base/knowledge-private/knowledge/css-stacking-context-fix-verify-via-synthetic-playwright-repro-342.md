---
title: CSS stacking-context fix verification via synthetic minimal Playwright repro, not full app boot
task: 342 (seo-god, PR #836, Content Browser Sources popover)
date: 2026-09-04
---

## Pattern

When a UI fix's whole correctness rests on a **CSS mechanism** (a stacking context
trap from `backdrop-filter`/`transform`/`filter`/`opacity<1` on an ancestor, a
`position` change, a portal escaping that ancestor), a real-browser check is
required by the Verification Gate — but booting the full app (backend + DB +
auth + seed data for websites/knowledge sources, in this case) to click through
the actual page is disproportionate to what the bug actually is: pure CSS
paint-order math that either holds or doesn't, independent of the app's real
data.

**Cheaper and just as rigorous**: build a minimal static HTML file that
reproduces only the exact DOM/CSS shape the two versions of the component
produce (old: absolutely-positioned menu nested inside the
`backdrop-filter` ancestor; new: portal to `document.body` with
`position: fixed`), open it with a real Playwright Chromium instance, and use
`document.elementFromPoint(x, y)` at the coordinates where the two elements
geometrically overlap to get an unambiguous topmost-element verdict — no
screenshot-diffing needed, though a screenshot is a cheap sanity check on top.

This is **not** a substitute for structural proof that the real component
actually produces the claimed DOM shape — that still needs its own check (here,
the PR's own RTL/jsdom tests asserting `menu.parentElement === document.body`
and `menu.style.position === 'fixed'`, which jsdom *can* verify since it's pure
DOM structure, not CSS layout). The synthetic repro's job is specifically to
verify the **CSS consequence** of that structure (does it actually escape the
stacking context), which jsdom cannot do at all (jsdom does not compute
stacking contexts or paint order) but a real browser engine does natively via
`elementFromPoint`.

Together: `jsdom RTL test → proves the component builds this exact DOM shape`
+ `real-Chromium synthetic repro → proves that DOM shape escapes the trap` is a
complete, honest verification chain for a CSS-mechanism bug, without needing
live app data.

## When to reach for this vs. a full E2E

- Full E2E (real app, real login, real seed data) is still the right call when
  the bug depends on real data shape, real API responses, or a multi-step user
  flow — the CSS mechanism is only *part* of the risk.
- The synthetic-repro shortcut is appropriate when: (a) the fix is provably
  scoped to a CSS/paint-order mechanism (confirmed via the diff — here, 2 files,
  120/4 lines, no logic changes beyond the portal + position tracking), and
  (b) booting the full app for this one check would cost materially more than
  the review itself (auth, seed data, multi-service boot).
- Always disclose the substitution explicitly in the review comment/confidence
  note (do not imply a full live-app check happened) — see the
  `review_confidence` comment on task 342 for the phrasing used.

## Reusable snippet

```python
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    browser = p.chromium.launch()
    page = browser.new_page(viewport={"width": 900, "height": 500})
    page.goto("file:///" + abspath_to_repro_html)
    topmost = page.evaluate("document.elementFromPoint(X, Y)?.id")
    # topmost == the fixed/portal element's id proves it escaped the trap
```

## Cross-links

Complements [[tsc-noemit-root-project-references-silent-noop-869egbcc1]] (also
seo-god/a client frontend review hygiene) and the general Verification Gate's
"UI work needs a real browser check" rule — this is the answer for *when the
real browser check should be a minimal synthetic repro instead of the full
app*.
