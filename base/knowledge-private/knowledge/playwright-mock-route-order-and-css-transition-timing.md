---
title: Playwright API-mock route ordering and CSS-transition timing traps in headless UI verification
source: task 869ea1dek (a client Insights, Manager Timeline mobile layout, v2 round)
type: pattern
date_integrated: 2026-07-29
tags: [playwright, testing, verification-gate, ui-verification, tailwind]
relevance_to_jengo: "The orchestration harness's VERIFICATION GATE requires a real browser check for every UI task. That check is almost always a scratch Playwright script with mocked API routes. Both bugs here produce a PASSING script that verifies the WRONG thing — the dangerous failure mode, not a crash."
---

# Playwright API-mock route ordering and CSS-transition timing traps

## Core Claims

1. `page.route()` handlers are matched in **reverse registration order** — the *last*
   registered matching handler runs first. A broad catch-all (`**/api/**`) registered
   *after* specific handlers (`**/api/timeline/stats*`) will intercept every matching
   request before the specific handler ever gets a chance, silently swallowing it.
2. `route.continue()` inside a catch-all does **not** fall through to the next
   registered handler for the same URL — it lets the browser make the real network
   request, which then fails (no backend running) and the app silently renders empty
   state instead of the mocked data.
3. Glob patterns without a trailing `*` (`**/api/timeline/stats`) do not match a URL
   with a query string appended (`?language=EN`) — a language/locale interceptor or
   any other query-param-appending axios interceptor will cause an apparently-correct
   route pattern to miss silently, falling through to whatever lower-priority handler
   *does* match.
4. A global `button { transition: background-color 250ms ease }` CSS rule (or any
   similar app-wide transition) means reading `getComputedStyle(el).backgroundColor`
   immediately after a state change that swaps the button's background can capture a
   **mid-transition blended color**, not the settled one. A check comparing "enabled
   button color == reference button color" will report a mismatch that isn't real.

## Key Concepts

- **LIFO route matching**: Playwright's own docs state the last-registered route
  "can always override all the previous ones" — this is by design, not a bug, but it
  inverts the instinct to register general-then-specific (as you would with Express
  middleware, where specific-then-general is also correct but for the opposite reason:
  Express matches in *registration* order, so specific-first still wins there too —
  the point is you cannot assume either framework's order and must verify).
- **Mid-transition read**: any CSS `transition` property on the element under test
  turns a synchronous-looking JS state change (React re-render → new className/style)
  into an asynchronous visual change. `getComputedStyle` reads the *current animated
  frame*, not the end state, unless you wait past the transition duration.

## Architecture / Mechanism

Concretely, in this session's verification script:

```js
// WRONG — catch-all registered last = highest priority = swallows everything
await page.route('**/api/timeline/stats', route => route.fulfill({ json: {...} }));
await page.route('**/api/**', route => {
  if (route.request().url().includes('/timeline/')) return route.continue(); // -> real network, fails
  route.fulfill({ json: {} });
});
```

```js
// RIGHT — catch-all first, specific handlers after (last-registered wins)
await page.route('**/api/**', route => route.fulfill({ json: {} }));
await page.route('**/api/timeline/stats*', route => route.fulfill({ json: {...} })); // trailing * for ?query
```

For the transition trap:

```js
await chatInput.fill('hello world');
await page.waitForTimeout(500); // > the 250ms button{transition} duration in index.css
const color = await sendBtn.evaluate(el => getComputedStyle(el).backgroundColor);
```

## Implications for Jengo

Both bugs are dangerous specifically because **they produce a green checkmark, not a
crash**. The empty-catch-all bug made a "populated" test scenario silently render the
"0 entries" empty state — every downstream assertion about *that* scenario becomes a
false positive on the wrong condition (an agent could ship a task believing the
populated-state header layout was verified, when only the empty state ever rendered).
The transition-timing bug produces a false *negative* — a genuinely-fixed color-match
bug reads as still-broken, potentially causing a second unnecessary code change to
"fix" something that was never wrong.

Since the VERIFICATION GATE mandates a real browser check for every UI task, this
class of mock-script bug will recur across many future sessions. The fix is cheap
once known (register the fallback route first; add a trailing `*` to any route glob
whose real request may carry query params; wait past any CSS `transition` duration
before reading computed style) — the risk is in the check silently validating the
wrong thing rather than erroring.

## Connections to Existing Knowledge

- Complements the existing `VERIFICATION GATE` requirement in the orchestration
  prompt (real browser check for UI work) — this doc is the "how to not fool
  yourself while satisfying it" companion.
- Same failure family as [[shared-tmp-curl-output-race-on-orchestration-host]]: a
  verification step that looks rigorous (headless Chromium, real DOM assertions) but
  is quietly checking stale/wrong data due to an infrastructure detail (route order /
  transition timing) rather than the actual UI code under test.
- Concrete repo instance: [[seo-god-dashboard-health-toast-e2e-spec-stale-mock-806]] —
  the exact catch-all-shadowing bug described here, found live in seo-god's own
  `dashboard-health-toast.spec.ts`, compounded by a second, unrelated stale-mock-shape
  bug that crashes the page under test.

## Actionable Takeaways

1. When writing a Playwright mock script with a broad fallback route, **register the
   fallback FIRST**, then register specific handlers afterward — the opposite of what
   feels natural.
2. Always add a trailing `*` to route globs unless you have specifically confirmed
   the real request never carries a query string (check axios interceptors/language
   params first).
3. Before reading `getComputedStyle` on any property that just changed via a state
   update, check the CSS for a `transition` on that property/selector and wait past
   its duration (or use `page.waitForFunction` polling for a stable value) rather than
   a short arbitrary timeout.
4. When a mock-driven check reports "0 entries" or an otherwise-empty state where you
   expected populated data, treat it as a mocking bug first, not a component bug —
   dump the actual network response body (`page.on('response', ...)`) before touching
   any application code.
