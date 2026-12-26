---
name: a client-insights-shell-token-verify-needs-box-sizing-border-box-3120
description: a static Playwright harness verifying a client-platform's max-width+margin:auto+padding shell tokens must reproduce the theme's global box-sizing:border-box reset, or margin:auto silently fails to center and the measured numbers are wrong
metadata:
  type: project
---

Verifying task 3120's round-2 fix (`.bi-col-stats__inner`/`.bi-col-stats__note` in
`page-collection.php` pointed at `var(--bi-shell-maxw)`/`var(--bi-shell-gutter)`) needed a static
Playwright harness: real `:root` token values copied from `main.css`, the exact modified rule
text, and a reference element using the already-shipped `.ch-page { max-width:
var(--bi-shell-maxw); margin: 0 auto; padding: 0 var(--bi-shell-gutter); }` pattern, loaded via
`file://` in headless Chromium at the task's required viewports (1440px, 1024px).

The first run was wrong — `.ch-page`'s own reference heading measured **48px** left edge at
1440px, not the expected 68px (margin `(1440-1400)/2=20` + gutter `48` at that clamp). The harness
had omitted one line: `main.css:114` sets `*,*::before,*::after { box-sizing:border-box;
margin:0; padding:0; }` sitewide. Without it (default `content-box`), a block with `width:auto`
plus `padding` fills 100% of the container MINUS the padding — its auto-computed width (1440 -
48 - 48 = 1344px) already sits under `max-width:1400px`, so the two-pass max-width-override
resolution that `margin:auto` centering depends on never triggers, and the box just left-aligns
with zero margin. `margin:0 auto` on a `max-width`-constrained box only centers once
`box-sizing:border-box` (or an equivalent that keeps padding from expanding the box past its own
`width`/`max-width`) is in effect — a well-known CSS trap, easy to reproduce by accident in any
scratch fixture that copies rule text but not the surrounding global reset.

**Why:** a synthetic verification fixture that copies the exact selectors under test but skips
the enclosing cascade (a global reset, a `:root` token block declared elsewhere) can compute
numbers that are confidently wrong in a way that looks like a real result — the harness ran
without error and produced a plausible, internally-consistent-looking number (48px is a real
gutter value elsewhere in this same design system, so it didn't look like nonsense).

**How to apply:** whenever building a static/isolated harness to verify ANY `max-width +
margin:auto (+ padding)` centering computation on a client-platform — or on any codebase using the
same pattern — copy `box-sizing:border-box` (check for the exact universal-selector reset rule,
usually near the top of the main stylesheet) into the fixture alongside the `:root` tokens and the
rule under test. More generally: when a synthetic verification harness's first-pass numbers look
plausible but don't match a value already cross-confirmed elsewhere (here, the PR's own body table
independently listed 48 as the *pre-fix* dashboard-shell value, not what the *post-fix* `.ch-page`
reference should read), don't trust the harness output at face value — debug the computed style
of the reference element itself (`getComputedStyle` dump of `width`/`margin`/`padding`) before
concluding the code under test is wrong. See
[[a client-insights-page-template-inline-style-block-orphaned-shell-3120]] for the task this
verification was written for.
