---
title: browser-extension content-script UI injected without Shadow DOM silently absorbs host-page CSS
source: JengoWork task 1527 (Password Manager board 12), 2026-09-05
type: discovery
date_integrated: 2026-09-05
tags: [playwright, browser-extension, shadow-dom, css-isolation, verification-pattern]
relevance_to_jengo: reusable for any content-script (or bookmarklet/widget-embed) UI injection task across any project
---

## Core Claims

1. A content script that injects UI (a button, a panel, a toast) directly into the host page's
   DOM tree with only inline `element.style.cssText` is NOT actually isolated from the host
   page's own stylesheets. Inline styles only beat a matching stylesheet rule for properties the
   script *explicitly* sets — any property left to its default (e.g. never setting `width`)
   is still governed by whatever the page's own CSS says for that element/tag, even a generic
   tag-selector rule the page author never intended to apply to a third-party extension's markup.
2. This is not a theoretical edge case — it reproduced immediately on a realistic fixture page.
   An injected `<button>` positioned via a flex-end-aligned wrapper (`display:flex;
   justify-content:flex-end`) was silently stretched to ~99% of its wrapper's width because the
   test page's own CSS had a plain `button { width: 100%; ... }` rule, and the injected button's
   own inline style never set `width`. Real-browser (Playwright) automation caught this
   immediately via a `Page.click` "element intercepts pointer events" failure when trying to
   click the underlying password field — the injected button's true rendered box, not its
   intended box, was covering the click target.
3. The durable fix is Shadow DOM (`element.attachShadow({mode:'open'})`), not enumerating every
   CSS property defensively. A shadow root's style rules cannot leak in from the host page's
   stylesheets (by design), and the host page's selectors cannot match elements inside the
   shadow tree at all — this closes the entire bug class in one mechanism instead of playing
   whack-a-mole with `!important`/explicit resets on each property.
4. The *host* element itself (the light-DOM anchor that owns the shadow root) is still exposed to
   generic page CSS (e.g. a page's own `div {}` reset). `all: initial;` on the host's inline
   style plus explicitly setting the specific positioning properties you need (`position`,
   `top`, `left`, `z-index`, `width`, `height`) afterward in the same declaration is enough,
   since inline declarations for those specific properties still win.

## Architecture / Mechanism

Concrete pattern used:
```ts
function attachShadowPanel(parent: HTMLElement) {
  const host = document.createElement('div');
  host.style.cssText = 'all: initial; position: absolute; z-index: 2147483647;';
  parent.appendChild(host);

  const shadow = host.attachShadow({ mode: 'open' });
  const style = document.createElement('style');
  style.textContent = `:host { all: initial; } .panel { /* all real visual styling here */ } button { all: unset; cursor: pointer; }`;
  shadow.appendChild(style);

  const container = document.createElement('div');
  container.className = 'panel';
  shadow.appendChild(container);
  return { host, container };
}
```
Position/size the `host` element from outside (it's a normal light-DOM node you control); build
all visible content inside `container`, styled via the shadow root's own `<style>` — page CSS
cannot reach it, and your CSS cannot leak out onto the page either.

Caught via a Playwright real-Chromium check: inject the compiled content-script bundle into a
fixture page with a minimal `window.chrome` shim (storage.local get/set + onChanged, plus a
stubbed runtime.sendMessage), then assert real geometry (`getBoundingClientRect`) and real
interaction (`page.click`, not just presence-in-DOM) against the injected elements. A pure
DOM-presence check (`querySelectorAll(...).length`) would NOT have caught this bug — the button
element existed, in the right place, with the right map bookkeeping; only an interaction-level
check (attempting to click the field underneath it) surfaced that its *rendered box* was wrong.

## Implications for Jengo

- Any task involving content-script/bookmarklet/embeddable-widget UI injection should default to
  Shadow DOM for anything visible-and-interactive, not just "append with inline styles" — the
  ailure mode here is silent (no console error, no build error) and only shows up as a confusing
  visual/interaction bug that could easily be misdiagnosed as a positioning-math error instead of
  a CSS-isolation gap.
- When verifying such UI with Playwright, include at least one real interaction assertion
  (`.click()`, not just element-count/geometry reads) against a fixture page that has its own
  non-trivial CSS (not a blank/minimal test page) — a bare-bones fixture with no conflicting
  page styles would never have surfaced this.

## Connections to Existing Knowledge

- [[embeddable-widget-shadow-dom]] — the same Shadow DOM isolation principle, already documented
  for a different embeddable-widget context; this entry adds the browser-extension content-script
  angle and the specific Playwright-interaction detection method.
- [[headless-verify-downloadable-browser-extension-via-unpacked-chromium-load-1142]] — a fuller,
  more rigorous verification pattern (`--load-extension` + `--headless=new`, real MV3 lifecycle)
  exists and should be PREFERRED over the lighter chrome-API-shim approach used in this session
  when a task's acceptance criteria are about the extension's install/lifecycle itself. The shim
  approach here was a legitimate, faster alternative because task 1527's acceptance criteria were
  about pure content-script DOM behavior (detection heuristic, UI anchoring, settings gating) that
  doesn't depend on the service-worker/manifest lifecycle at all — but the full unpacked-load
  pattern should be the first thing checked for, not skipped by default, on any future
  extension-verification task.
- [[passwordmanager-extension-orphaned-duplicate-content-scripts-and-recurring-invasive-popup-1527]]
  — the refinement-session finding that originated this task; this entry documents the
  implementation-session's own verification discovery on the same task.

## Actionable Takeaways

- Default to Shadow DOM for any content-script-injected visible/interactive UI element.
- When Playwright-verifying injected UI, always include a real `.click()`/interaction check
  against a fixture page with realistic (non-trivial) CSS, not just element-presence assertions.
- Before choosing a lighter verification shim over the full `--load-extension` real-lifecycle
  pattern, confirm the task's acceptance criteria don't actually depend on extension lifecycle
  behavior (service worker, manifest permissions, popup rendering) — if they do, use the fuller
  pattern from task 1142's knowledge doc instead.
