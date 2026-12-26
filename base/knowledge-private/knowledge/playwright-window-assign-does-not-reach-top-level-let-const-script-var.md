---
title: "Playwright `window.X = value` doesn't reach a top-level `let`/`const` variable in a plain `<script>` tag"
source: "task 869egcqgg, waterkaart (<github-org>/waterkaart) PR #23 review, 2026-08-10"
type: discovery
date_integrated: 2026-08-10
tags: [playwright, browser-verification, javascript-scoping, headless-orchestration, false-negative]
relevance_to_jengo: "Jengo repeatedly does headless Playwright verification of live/deployed pages (see the extensive pattern library in jengo-system-private/CLAUDE.md under 'Browser MCP / Playwright'). A wrong assumption about how to fake page state produces a false NEGATIVE that looks exactly like a real bug — the review would have wrongly sent a clean PR back to CHANGES REQUESTED."
---

# Playwright `window.X = value` doesn't reach a top-level `let`/`const` script variable

## Core Claims

1. In a classic (non-`type="module"`) inline `<script>` tag, a top-level `var` declaration
   (and a plain function declaration) becomes a property of the global object (`window` in a
   browser) — but a top-level `let`/`const` declaration does **not**. It lives in a separate
   "script scope" lexical environment that shadows `window` for reads/writes of that identifier,
   but is never itself attached to `window`.
2. This means `page.evaluate("window.foo = 1")` and `page.evaluate("foo")` (bare identifier)
   can silently reference two *different* storage locations when `foo` was declared with
   `let`/`const` — writing to `window.foo` creates a harmless new global property that the
   app's own code never reads, while the app's real internal `foo` is untouched.
3. There is no error, no warning, no exception anywhere in this — both the write and every
   subsequent read succeed silently, they just don't talk to each other.
4. The only reliable way to change such internal state from outside the page is to either (a)
   trigger the real code path that legitimately sets it (a real user action, a real browser API
   like `navigator.geolocation` via Playwright's `context` options), or (b) if the variable is
   read inside a function you can call directly, invoke that function via `page.evaluate` and
   let it run the assignment itself (since code *inside* the same script scope closure can still
   see and mutate the `let` variable normally — only cross-boundary access via `window.` is blocked).

## Key Concepts

- **Script scope**: the implicit lexical environment created for `let`/`const`/`class`
  declarations at the top level of a `<script>` tag (or module). Distinct from the global
  object. Introduced by ES2015 specifically so top-level `let`/`const` wouldn't pollute
  `window` the way `var` always has.
- **False negative from a test harness bug**: when a verification script's *own* mechanism for
  simulating state is wrong, it produces a result indistinguishable from the code under test
  actually being broken — the failure mode looks identical from the outside.

## Architecture / Mechanism

Concretely, in the reviewed file (`waterkaart` — `www/index.html`, a single-file Leaflet app
with no build step, no modules):

```js
let DATA, map, me=null, watchId=null, meMarker=null, meCircle=null, meOnWater=null;
...
watchId=navigator.geolocation.watchPosition(pos=>{
  me=[pos.coords.latitude,pos.coords.longitude]; ...
});
```

`me` is read inside `popupHtml()` to decide whether to render the "Startpunt hier" (set start
point) button — the exact behavior a PR was changing (hide that button once the user has
shared their live location). A first verification attempt did:

```js
await page.evaluate("window.me=[52.74,6.07]; if(window.render) render();")
```

This ran without error, `render()` executed, popups reopened — but the button was still there,
suggesting the fix was broken. It wasn't: `window.me` and the script's own `me` are unrelated
storage. The fix was to actually mock geolocation permissions/coordinates at the Playwright
`context` level and drive the real "Locatie aanzetten" button, letting the page's own
`watchPosition` callback set `me` itself:

```python
context = await browser.new_context(
    geolocation={"latitude":52.7397,"longitude":6.0778},
    permissions=["geolocation"],
)
...
await page.click("#lsPrimary")  # "Locatie aanzetten" — real button, real code path
```

After that, `me` was genuinely set (confirmed via `page.evaluate("typeof me !== 'undefined' ? me : 'not in scope'")` — note this bare-identifier read *does* correctly see the script-scope `me`, only the `window.me` write path was the problem), and the popup correctly stopped rendering the button — matching the PR's own claim.

## Implications for Jengo

- When faking page state for a Playwright verification against a single-file / no-module app,
  never assume `window.X = value` reaches an app's internal variable — check whether the
  variable was declared with `var`/is a bare global function, or with `let`/`const` at script
  top level. When in doubt, prefer driving the REAL code path (a real click, a real mocked
  browser API like geolocation/clock/fetch) over hand-injecting internal state.
- A bare-identifier read via `page.evaluate("someVar")` DOES correctly resolve a top-level
  `let`/`const` (evaluate's injected script runs inside the page's own global scope chain, so
  identifier lookup still finds it) — it's specifically the `window.`-prefixed write/read that
  diverges. This asymmetry (read-by-name works, write-via-window doesn't reach the same thing)
  is exactly what makes the bug easy to miss: a read-only sanity check can look consistent right
  up until you rely on an external write.
- Before reporting a live-browser check as "confirms a regression," rule out the test
  harness itself as the source of the negative result, especially for any state set by a
  callback-driven browser API (geolocation, notifications, clipboard) where Playwright has a
  purpose-built, real mock at the `browser.new_context()` / `page` level — use that instead of
  hand-rolling one via `page.evaluate`.

## Connections to Existing Knowledge

- Extends the existing Playwright/headless-verification pattern library in
  `jengo-system-private/CLAUDE.md` ("Browser MCP / Playwright" section) — a new specific gotcha
  for single-file/no-build apps with top-level `let` state, alongside the already-documented
  transient-install pattern
  (`knowledge/headless-orchestration-no-browser-mcp-transient-playwright-install.md`).
- Same family as `knowledge/review-raw-data-field-vs-consumer-js-rendering-false-positive.md`
  (a verification step reading the wrong signal produces a confident wrong conclusion) — this
  is the mirror case: a verification step *writing* the wrong signal.

## Actionable Takeaways

- Grep the target script for the exact declaration keyword (`var`/`let`/`const`/bare function)
  of any variable you intend to fake via `page.evaluate("window.X = ...")` before relying on it.
- Prefer Playwright's built-in mocks (`context.set_geolocation`, `context.grant_permissions`,
  `page.clock`, `page.route`) over manual `window.X` injection whenever the state in question is
  normally set by a real browser API callback.
- If a "regression" only shows up right after an internal-state injection you wrote yourself,
  treat the injection method as a suspect before the app code.
