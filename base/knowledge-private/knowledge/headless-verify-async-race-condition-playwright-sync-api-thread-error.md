---
title: Headless verification of an async race condition needs Playwright's async API, not sync API + threading
source: task 3410 (JengoMail, 2026-09-16)
type: pattern
date_integrated: 2026-09-16
tags: [playwright, headless-verification, race-condition, react, async]
relevance_to_jengo: recurring VERIFICATION GATE pattern — this orchestration host frequently
  needs a real browser check for a frontend fix, and a request-sequencing/race-condition fix
  specifically needs genuinely concurrent, independently-timed mocked API responses to prove
  the fix actually resolves the race rather than merely looking plausible.
---

# Headless verification of an async race condition: use Playwright's async API

## Core Claims
1. Playwright's Python **sync API** (`from playwright.sync_api import sync_playwright`) cannot
   safely run a `route.fulfill()` call from inside a manually spawned `threading.Thread` —
   it throws `greenlet.error: Cannot switch to a different thread` on every such call.
2. The failure is silent in effect: the browser-visible outcome can still look correct (the
   HTTP response body does get delivered under the hood) while stderr fills with unhandled
   exceptions in the background threads — easy to mistake for "harmless noise" instead of
   "this test's timing guarantees are not trustworthy."
3. Playwright's **async API** (`from playwright.async_api import async_playwright`) has no such
   restriction: a route handler can `await asyncio.sleep(delay)` before `await route.fulfill()`,
   and multiple in-flight route handlers backed by the same asyncio event loop genuinely
   interleave — this is what a race-condition test needs (two requests both in flight before
   either resolves, with the later-clicked one resolving first).

## Key Concepts
- **Sync API greenlet model:** Playwright's Python sync wrapper runs a background asyncio loop
  in its own OS thread and uses greenlets to make the calling (main) thread block-and-resume
  around each awaited call. Calling a sync-API method (`route.fulfill()`) from a *different*
  Python thread than the one the greenlet machinery is tracking breaks that handoff.
- **Async API concurrency:** with `async def handle_route(route): ...` registered via
  `await page.route(...)`, each intercepted request's handler runs as its own coroutine on the
  SAME event loop as the rest of the script — `asyncio.sleep()` inside one handler yields control
  back to the loop, letting a second handler (e.g. a fast, low-delay mocked response) start and
  finish first. No manual threading needed, and none of the greenlet errors occur.

## Architecture / Mechanism
Minimal working shape for a race-condition fixture:
```python
import asyncio
from playwright.async_api import async_playwright

DELAY_S = {100: 1.5, 200: 0.05}  # uid -> simulated latency

async def handle_route(route):
    uid = ...  # parsed from route.request.url
    delay = DELAY_S.get(uid, 0)
    if delay:
        await asyncio.sleep(delay)
    await route.fulfill(status=200, content_type="application/json", body=json.dumps(...))

async def run():
    async with async_playwright() as p:
        browser = await p.chromium.launch()
        page = await browser.new_page()
        await page.route("**/api/**", handle_route)
        ...
        await page.click("text=OLD SLOW MESSAGE")
        await page.wait_for_timeout(150)  # ensure the slow request actually started
        await page.click("text=NEW FAST MESSAGE")
        await page.wait_for_timeout(2000)  # let BOTH resolve, slow one included
        ...

asyncio.run(run())
```
A `fetch_log` list appended to from inside `handle_route` (`("start", uid)` / `("resolve", uid)`)
is cheap, durable proof the two requests genuinely overlapped — e.g.
`[('start', 100), ('start', 200), ('resolve', 200), ('resolve', 100)]` shows both started before
either resolved, and the fast one resolved first, which is exactly the scenario a
request-sequencing guard (`useRef` token incremented per call, checked before every `setState`)
needs to be tested against.

## Implications for Jengo
- Whenever a VERIFICATION GATE check involves proving a **timing-dependent** frontend fix (a
  race condition, a debounce, an abort-on-newer-request guard), default straight to Playwright's
  **async** Python API with `asyncio.sleep()`-based mocked delays — do not reach for the sync API
  + `threading.Thread` combination even though it is the more familiar pattern from most other
  headless-verification write-ups in this knowledge base (which are typically about static
  content/CSS/auth, not timing).
- A cheap, high-value discriminator step: after getting a PASS result, **temporarily revert the
  fix** (`git stash` in the worktree) and re-run the identical test. If it does not also FAIL on
  the unpatched code, the test isn't actually exercising the bug — fix the test, not the code.
  This caught nothing wrong in task 3410's case, but it is a fast, mechanical way to rule out a
  test that passes for the wrong reason (e.g. timing that happens to work out regardless of the
  guard).

## Connections to Existing Knowledge
- Sibling to the general `python -c "import playwright"` transient-install pattern already
  documented across many `headless-verify-*` knowledge docs referenced from
  `jengo-system-private/CLAUDE.md`'s "Debugging & Testing" section — this doc adds the
  race-condition-specific gotcha that general pattern doesn't cover.
- Related to `jengo-knowledge-private/knowledge/taskmanager-testing-failed-report-not-reproducible-pwa-cache-suspect-1550.md`
  and other entries in the same CLAUDE.md list about Playwright/Vite dev-server quirks — this is
  a different failure axis (Python-side threading model) rather than a browser/bundler quirk.

## Actionable Takeaways
- Default to `async_playwright` for any headless verification script that needs two or more
  mocked API responses to resolve in a specific, non-trivial relative order.
- Treat `greenlet.error: Cannot switch to a different thread` (or any unhandled exception noise
  from a Playwright sync-API route handler run off-thread) as a hard signal to switch APIs, not
  as safe-to-ignore stderr chatter — the timing guarantees under sync-API-plus-threading cannot
  be trusted even when the final assertions happen to pass.
- Always pair a race-condition-fix Playwright test with a revert-and-rerun check before treating
  a PASS as real verification evidence.
