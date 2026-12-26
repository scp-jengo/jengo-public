---
title: Native <select>/<option> popup ignores <select>'s own background — fix with an element-level shared rule
source: task 869ebn59b, a client-platform, 2026-07-31
type: pattern
date_integrated: 2026-07-31
tags: [css, accessibility, dark-mode, native-form-controls, dropdown, contrast]
relevance_to_jengo: recurring class of bug across every project with a dark/themed UI and native <select> elements — cheap to diagnose and fix once the mechanism is understood, easy to misdiagnose as "random browser flakiness" otherwise
---

# Native `<select>`/`<option>` popup styling gap

## Core Claim

A browser renders the CLOSED `<select>` box using the select element's own computed style
(inherited color/background apply normally), but renders the OPEN option-list popup from
each `<option>`'s **own** computed style — NOT by inheriting the select's background. A
`<select>` whose box is explicitly themed (dark background + light text, or vice versa) but
whose `<option>` children have no explicit `background-color` can fall back to the browser's
UA-default popup row background (commonly white), while the option's `color` is still
inherited from the select — producing exactly "near-white text on a white background," or the
inverse in light mode.

## Why It's Easy to Miss

- The closed box renders correctly (it's the one thing most people test), so the bug looks
  fixed until someone actually opens the dropdown.
- `color` inherits from ancestor to `<option>` by default, so text color often looks
  "intentional" even when nobody explicitly styled it — masking that `background-color` did
  NOT similarly inherit.
- It reproduces inconsistently across browsers/OS (some engines are more forgiving about
  inheriting into the popup than others), so a report from one tester ("looks fine to me")
  can wrongly close out a bug another tester still sees.

## Detection

1. Grep every `<select` usage across the codebase (theme PHP/HTML, every React/Vue app).
2. For each distinct *styling pattern* used (a shared utility class, a bare unstyled select,
   a component-local class), check whether `option` (not just `select`) has an explicit
   `background-color` AND `color` somewhere in the cascade.
3. Automated verification without a real multi-browser rig: render the actual compiled CSS
   in a headless browser (Playwright) and read `getComputedStyle(optionElement).color` /
   `.backgroundColor` directly — this is deterministic and doesn't depend on whether the
   OS actually paints the popup in headless mode (it often doesn't, making a screenshot of
   the *open* list unreliable evidence either way).

## Fix — Shared Rule, Not Per-Component

Add ONE rule per CSS surface instead of touching every component:

```css
select { color: var(--fg); background-color: var(--surface); }
select option { color: var(--fg); background-color: var(--surface); }
select:disabled, select option:disabled { color: var(--muted); }
select:invalid { color: var(--muted); } /* required + unselected "placeholder" option */
```

This works because CSS specificity is evaluated per-property: existing component classes
(`.input`, `bg-*` Tailwind utilities, `FIELD_CLS`, etc.) still win for whatever properties
THEY declare on the box (a bare-element `select` rule always loses to any class selector),
but nothing else in a typical codebase targets `option` at all — so the shared rule fills
that gap for every select, past and future, without per-component edits.

Also set `color-scheme: light`/`dark` on `:root` (and the dark-mode class root, if the app
toggles themes) — this tells the browser which UA-default palette to assume for any native
chrome the author CSS doesn't fully override (scrollbars, disabled-state defaults, and a
fallback for select popups on engines that respect it).

## CSS Comment Gotcha (self-inflicted, caught by CI/build)

Writing `ring-*/bg-*` (or any text containing `*/`) inside a CSS `/* ... */` comment
prematurely closes the comment — the rest of the intended comment text gets parsed as real
CSS and breaks the build (Lightning CSS / esbuild / postcss all error on it, don't silently
ignore it). Always grep a newly-written CSS comment for a literal `*/` substring before
treating a CSS-only change as done; `npm run build` catches it, but it's a wasted round-trip.

## Implications for Jengo

- Any task describing "dropdown/select text unreadable," "white on white," or "can't read the
  options" in a themed (dark-mode-capable) app should start with this mechanism, not a
  per-instance color tweak — check whether `<option>` has its own explicit background before
  looking anywhere else.
- When multiple per-component selects already have individually-correct box theming but the
  bug still gets reported, that's a strong signal the gap is at the `option` level
  specifically, not the box.
- This generalizes beyond a client — any WordPress theme + React admin combo (Hazina, other
  client sites) with a dark palette and native selects is a candidate for the same bug.

## Connections to Existing Knowledge

- a client-platform tasks 869e3bgqz / 869e2qwpx (PR #455, #470) fixed a narrower, earlier
  version of this bug class: a `<select>` missing its themed CLASS entirely (box-level —
  no background/color set at all). That fix pattern doesn't cover the case this document
  addresses, where the box IS correctly themed but `<option>` is not — the more general,
  systemic root cause across the codebase (task 869ebn59b, PR #737).

## Actionable Takeaways

- When auditing "site-wide" styling bugs, prefer ONE shared CSS rule targeting the bare
  element over N per-component patches — cheaper to write, review, and keep correct as new
  components are added.
- Verify native-control CSS fixes via `getComputedStyle` on the actual rendered element in a
  headless browser, not by trying to screenshot the OS-native popup (unreliable/absent in
  headless mode) and not by reasoning about the CSS alone (inheritance vs. explicit
  declaration is exactly the kind of thing that looks right on paper and isn't).
