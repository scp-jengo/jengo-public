---
task: 869et6py8
repo: a client Insights (a client-platform)
date: 2026-08-31
---

# Confirming a speculative CSS clipping bug during REFINEMENT, not just review/implementation

## Pattern
A backlog ticket's own description said "likely root cause, not yet visually confirmed on a
real device" for a mobile dropdown clipping bug (`.bi-nav__lang-menu` cutting off the left
side of language labels). Rather than writing the refined spec around an unconfirmed
hypothesis, the hypothesis was confirmed in the same refinement pass, before drafting
Done-when/How-to-test — using the exact static-fixture + transient-Playwright technique
`CLAUDE.md` already documents for REVIEW/verification sessions (see its "headless-verify-css"
family of notes), just run one stage earlier in the task lifecycle.

Steps: extract the real markup fragment (`header.php`'s nav block, copied verbatim — button
classes, ids, DOM order, all real), link the theme's actual unmodified CSS files via
`file://` `<link>` tags in real enqueue order (`main.css`, `icons.css`, `nav.css` — order
matters, later files override earlier ones), add the `.is-open` state class directly in the
static markup (no need to simulate the real click-to-open JS), then load it in
`npm install --no-save --no-package-lock playwright` + `npx playwright install chromium` at
the target viewport and read `getBoundingClientRect()` off the real elements.

Result: `#bi-language-menu` reported `left: -45.7px` at both 375x667 and 390x844 — confirmed,
not speculated — and the screenshot showed literally "LISH"/"ERLANDS"/"TSCH" where
"English"/"Nederlands"/"Deutsch" should render, matching the user's live report exactly.

## Root cause worth generalizing: `right: 0` anchors to the nearest positioned ancestor, not the viewport edge
A `position: absolute; right: 0` dropdown reads, intuitively, as "hugs the screen's right
edge." It doesn't — it hugs its nearest `position: relative` ancestor's right edge. Here that
ancestor (`.bi-nav__language`) is the FIRST of several siblings inside a flex row
(`.bi-nav__right`: language trigger, then search toggle, then an "Ask AI" icon, then a
tour/info icon) — so on mobile, where those icons still take horizontal space, the anchor
point itself already sits well to the left of the viewport's true right edge. A 180px-wide
panel extending purely leftward from that inner point drifts off-screen even though nothing
about the panel's own CSS looks wrong in isolation.

**Corollary for reviewing any fix:** a plain `max-width: calc(100vw - Npx)` clamp is not
sufficient here — it bounds the panel's width but doesn't move its anchor, so it can still
start off-screen if the anchor point itself is far enough left. A correct fix has to either
reposition the containing block (anchor from `.bi-nav__right`/the bar instead of
`.bi-nav__language`), or clamp the computed `left`/`transform` explicitly, not just cap
`max-width`.

## Reuse
Any ticket whose own description flags an analysis as "likely, not yet confirmed" is a
signal to spend the refinement pass confirming it for real when the bug is CSS/DOM-shape
driven (no backend, no auth, no live data needed) — it costs one static-fixture render, and
it upgrades the spec from a guess to a grounded, screenshot-verified Technical Notes section
that the eventual implementer can trust instead of re-deriving. The specific "`right: 0`
anchors to the positioned ancestor, not the viewport" trap is worth checking on any
absolutely-positioned dropdown/menu/tooltip bug report in this codebase (or any flexbox nav
with icons following the anchored element) before accepting a `max-width`-only fix as
sufficient.

See also: `headless-verify-css-opacity-fix-via-git-show-before-after-file-harness.md` (same
static-fixture-plus-real-CSS technique, applied in a review/before-after context instead of
pre-spec confirmation).
