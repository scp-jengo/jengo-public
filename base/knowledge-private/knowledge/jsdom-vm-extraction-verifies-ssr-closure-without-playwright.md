---
name: jsdom-vm-extraction-verifies-ssr-closure-without-playwright
description: How to independently re-run a vanilla-JS SSR closure (e.g. a client-platform's main.js dual-render-owner functions) against synthetic markup using jsdom + Node's vm module, when no Playwright/browser tool is available — instead of trusting an implementer's unverifiable "ran a jsdom fixture, not committed" claim.
metadata:
  type: project
---

## The gap this closes

a client-platform's dual-render-owner convention (React `useHeroCinema.ts` +
its SSR mirror `main.js`'s `initHeroCinema()`) means every fix to the React
hook must be mirrored into a plain IIFE-style vanilla JS function, and PR
authors routinely claim verification like "ran the real, unmodified main.js
in a jsdom fixture built from front-page.php's actual markup shape (not
committed, throwaway)". A reviewing session has no way to check that claim
without either (a) trusting it outright, or (b) standing up a real browser.
Per [[headless-orchestration-no-browser-mcp-transient-playwright-install]],
Python Playwright is usually available — but for a plain non-module script
like `main.js` (a single `(function(){ ... }())` IIFE that self-executes on
`DOMContentLoaded`), a full browser is overkill and slow to wire into a
review session.

## The technique (confirmed working, task 869ehvp1v round 2, PR #1052)

1. **Identify the target function's line range.** These SSR mirrors are
   almost always one large named function nested inside the outer IIFE
   (e.g. `initHeroCinema()`) that closes over everything it needs
   (`pickFeature`, `activate`, history/state vars) — no external module
   dependencies. Find its start/end with
   `grep -n "^    function " main.js` (top-level functions are indented
   one level inside the IIFE; the next top-level function marks the end).
2. **Extract that function's source verbatim** with `sed -n
   '<start>,<end>p' main.js > extracted.js` — do not hand-copy or
   retype it; verbatim extraction is what makes this "the real, unmodified
   code" rather than a reimplementation that could hide the very bug being
   checked.
3. **Build synthetic markup** matching exactly what the function's
   `querySelector`/`dataset` calls expect (grep the extracted function for
   every `.querySelector`/`dataset.` reference to enumerate required
   classes/attributes — for Hero Cinema: `.bi-hero-cinema`,
   `.bi-hero-cinema__frame` (2+, with `data-title`/`data-url`),
   `[data-hero-prev]`/`[data-hero-next]`, and a
   `#bi-hero-feature-pools` JSON `<script>` tag).
4. **Load it via `jsdom`** (already present in `node_modules` of any repo
   using vitest+jsdom, e.g. `wordpress/react-frontend/node_modules/jsdom`
   — no separate install needed) and run the extracted source with Node's
   built-in `vm.createContext(window)` / `vm.runInContext(...)`, wrapping
   it in an IIFE that declares the outer-scope variables the function
   closes over but which live outside the extracted range (e.g.
   `heroCinemaCleanup`, `openHomePhotoLightbox`, `reduceMotion` for
   `initHeroCinema`) — grep the extracted file for any identifier used but
   not declared inside it to find these.
5. **Do NOT re-bind `global.setTimeout`/`global.setInterval`/etc to
   `window`'s versions in the outer Node process.** `vm.createContext(window)`
   already makes `window` the global object for code executed *inside* the
   vm — identifiers like `setTimeout`, `document`, `Image` resolve against
   it automatically. Overwriting Node's own `global.setTimeout` with a
   `.bind(window)` version causes infinite recursion (jsdom's internal
   timer scheduling calls back into the outer global it expects to be
   Node's native timer) — confirmed via `RangeError: Maximum call stack
   size exceeded` in `jsdom/lib/jsdom/browser/Window.js`.
6. **Dispatch real DOM events** (`el.dispatchEvent(new window.Event('click',
   {bubbles: true}))`) against the actual buttons the function wired
   listeners to, and assert on real rendered text content
   (`.textContent`) — this exercises the exact same code path a live
   click would, not a hand-called internal function.
7. **Expect the process to hang after printing results** if the function
   under test calls `setInterval` (autoplay timers, polling) — Node keeps
   the event loop alive for any uncanceled interval. The script's own
   `console.log`/assertions will have already run and flushed; kill the
   backgrounded process once its output is captured rather than waiting
   for a natural exit.

## Why this matters

This makes an implementer's "ran main.js in jsdom, not committed" claim a
verification most future review sessions can now *independently redo* in a
few minutes rather than either trusting it blindly or skipping SSR-path
verification entirely and only checking the React side (which vitest+RTL
already exercises via a real test file). Confirmed on task 869ehvp1v round 2:
reproduced the owner's exact reported click sequence (Next, Next, Previous,
Previous, Next, Next) against the real, unmodified `initHeroCinema()` and
confirmed the redo/undo history pointer fix restores the exact prior frame
rather than re-randomizing — the same invariant the PR's committed vitest
regression test proves for the React side.

## Related

- [[back-stack-without-redo-vs-undo-redo-pointer-869ehvp1v]] — the bug this
  verification technique confirmed was fixed.
- [[headless-orchestration-no-browser-mcp-transient-playwright-install]] —
  the general "check before assuming no browser is available" rule; this
  doc is the lighter-weight alternative for single-IIFE vanilla JS closures
  specifically, where a full browser isn't necessary.
