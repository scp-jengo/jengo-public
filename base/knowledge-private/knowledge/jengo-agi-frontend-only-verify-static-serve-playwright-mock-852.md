---
title: Verifying a pure Vue-template/computed change in jengo-agi's wwwroot/index.html without booting the .NET backend
source: task 852 (jengo-agi, "total-tasks-per-lane summary header on the Pipeline tab")
type: pattern
date_integrated: 2026-08-28
tags: [jengo-agi, playwright, verification, headless-orchestration, vue, wwwroot]
relevance_to_jengo: extends the existing jengo-agi-isolated-harness pattern (backend-focused)
  to the frontend-only case — most jengo-agi UI tasks (a new computed, a new table column, a
  new summary widget) never touch Program.cs/C# at all, and the backend-harness pattern is
  needless overhead for them.
---

# Verifying a frontend-only jengo-agi change via static serve + Playwright route mocking

## Core Claims

1. `jengo-agi/wwwroot/index.html` is a single-file, no-build-step Vue 3 SPA loaded from CDN
   (`unpkg.com/vue@3`). A pure frontend change (a new `computed`, new template markup) can be
   verified in a REAL browser against the REAL shipped file without booting the .NET backend
   at all, and without the risk of a second live jengo-agi process double-dispatching agents
   on this same orchestration host (the risk the existing isolated-Kestrel-harness pattern was
   built to avoid for backend changes).
2. Serve `wwwroot/` with `python -m http.server <port>` from inside the worktree, then drive it
   with Playwright and `page.route("**/api/**", handler)` to fulfill every API call the page
   makes on mount with synthetic JSON — this exercises the exact production Vue template +
   script tag, not a hand-copied re-implementation of the logic under test.
3. `onMounted` in this app fires ~16 `loadXxx()` calls via `Promise.allSettled` — nearly all are
   individually try/caught, so a generic `{}` fallback response for any unmatched `/api/**`
   route is enough to avoid a page crash; only the endpoints the feature under test actually
   reads (`/api/projects`, `/api/task-counts/all` for Pipeline-tab work) need realistic payloads.
4. The SignalR hub connect (`/jengo-agi/dashboardHub`) will fail against a plain static file
   server (negotiate 501) — this is expected harness noise, not a real regression; filter it
   out of the console-error check rather than trying to mock a WebSocket hub.

## Key Concepts

- **Cross-check via DOM, not re-derivation:** for a "totals equal the sum of visible per-row
  cells" acceptance criterion, write the Playwright assertion as an independent DOM scrape that
  sums every visible per-project `<td>` in both tables and compares it to the rendered totals —
  this is stronger evidence than asserting against the same mock data used to seed the page,
  since it proves the RENDERED result is internally consistent, not just that the mock was
  echoed back correctly.
- **A generic `{}` mock response for an unrelated endpoint (e.g. `/api/backups` returning `{}`
  instead of `[]`) can trigger a real Vue computed to throw (`backups.value.filter is not a
  function`) and, in this app specifically, that error path renders a **full-page modal overlay**
  (`position:fixed;inset:0`, high z-index) that visually looks like nothing changed but silently
  intercepts every subsequent click.

## Architecture / Mechanism

Playwright's `force=True` on `page.click()` skips Playwright's OWN actionability checks
(visible/stable/receives-events) but does **not** change how the real browser resolves a mouse
click — the browser still dispatches to whatever DOM element is actually topmost at that
screen point. If a full-page overlay is covering the target button, `force=True` clicks the
overlay, not the button, and the click silently no-ops with zero error from Playwright itself
(it reports success). The only clue is that the awaited state change never happens.

**Fix that actually works:** bypass browser hit-testing entirely — resolve the target element
in `page.evaluate()` and call `.click()` on it directly:
```python
page.evaluate("""() => {
    const btn = Array.from(document.querySelectorAll('button'))
        .find(b => b.textContent.includes('Refresh Counts'));
    btn.click();
}""")
```
This fires the same native `click` Event (Vue's `@click` still receives it via its own
delegated/native listener), it just skips the browser's real-cursor hit-test, so an
unrelated overlay from a harness-only mocking artifact can't intercept it.

**Debugging technique that found the overlay in the first place:**
```python
page.evaluate("""() => {
    const r = btn.getBoundingClientRect();
    return document.elementFromPoint(r.left+r.width/2, r.top+r.height/2).outerHTML;
}""")
```
`document.elementFromPoint()` at the target's own center is the fastest way to confirm what a
real click would actually hit, before spending time guessing at selectors or toast timing.

## Implications for Jengo

- Don't reach for the heavier isolated-Kestrel-harness pattern (`jengo-agi-isolated-harness-
  verify-without-booting-live-orchestrator.md`) when the diff never touches a `.cs` file —
  `dotnet build` clean is still worth running as a fast regression check, but the actual UI
  verification is cheaper and safer via static-serve + route mocking.
- When a Playwright click silently fails to produce its expected effect (no exception, no
  timeout, state just doesn't change) on THIS app specifically, suspect the full-page overlay
  before suspecting the selector or the underlying Vue binding — check what's actually at the
  target's screen coordinates before debugging the feature code.
- Mock unrelated API endpoints with the SHAPE the app's own code expects (arrays as `[]`, not
  `{}`), not just any 200 JSON — a shape mismatch on an unrelated endpoint can corrupt the
  verification of the endpoint you actually care about via this overlay side-channel.

## Connections to Existing Knowledge

- Extends [[jengo-agi-isolated-harness-verify-without-booting-live-orchestrator]] (backend/API
  case) with the frontend-only case.
- Same family as [[headless-orchestration-no-browser-mcp-transient-playwright-install]] (using
  transient Python Playwright when no MCP browser tool is available in headless orchestration).
- Same family as [[playwright-route-swap-bundle-on-live-origin-verify-pr]] (route interception
  to isolate a PR's own code from a live/shared backend) — this pattern goes one step further
  by not touching any live/shared origin at all, using a fully local static server instead.

## Actionable Takeaways

- For any future jengo-agi `wwwroot/index.html`-only task: default to static-serve +
  `page.route("**/api/**", ...)` mocking over booting the real app, unless the change also
  touches `Program.cs`/a C# service.
- If a Playwright click "does nothing" with no error on this app, immediately check
  `document.elementFromPoint()` at the target before anything else.
- Always mock array-typed endpoints as `[]`, not `{}`, even for endpoints unrelated to the
  feature under test — a wrong shape elsewhere in the page can silently block verification of
  the actual feature via the session-expired-style overlay.
