---
title: Fixed-position composer overlaps an App-level footer the task description blamed on the wrong file
source: task 869ea1dek (a client Insights, a client-platform), PR #709/#724 review, 2026-07-29
type: discovery
date_integrated: 2026-07-29
tags: [a client-platform, mobile-layout, position-fixed, review-protocol, tailwind, react-router]
relevance_to_jengo: recurring review-time trap — a bug report's own "technical notes" can point at the wrong file, and a diff-only review of Timeline.jsx alone would never find the real cause
---

# Fixed-position composer overlaps an App-level footer

## Core Claims

1. A `position: fixed; bottom: 0` element inside a page component always paints over
   whatever the BODY happens to be scrolled to, regardless of that page component's
   own `overflow: hidden` — fixed positioning is relative to the viewport, not to an
   ancestor's overflow box (unless that ancestor is transformed).
2. `Timeline.jsx` sets its own root div to `height: 100vh; overflow: hidden` and assumes
   it is the sole content of the viewport. That assumption is false unless the parent
   `Layout` in `App.jsx` also locks page-level scroll for that route — and in this repo
   it only does so for `/chat` (`isAgents = location.pathname.startsWith('/chat')`,
   `backend/frontend/src/App.jsx:59`), not `/timeline`.
3. Because the lock is missing, the page BODY can still scroll on mobile, dragging
   Timeline's own 100vh box past the top of the viewport and revealing whatever
   `App.jsx` renders after `<main>` — in this case a global `<footer>` containing a
   decorative Ettore a client quote (`App.jsx:304`). The `position: fixed` composer bar
   stays glued to the visible viewport bottom throughout, so it visually slices through
   the footer content once body-scroll reaches it.
4. The task's own "Technical notes" section told the reviewer to `grep -n "Nothing is
   too beautiful" backend/frontend/src/pages/Timeline.jsx` — the string isn't in that
   file at all; it's in `App.jsx`. A reviewer who trusts the task's own file pointer
   and doesn't independently grep the whole repo will fail to find the bug's actual
   location.
5. `App.jsx` already contains the exact reusable pattern needed to fix this class of
   bug: the `isAgents` conditional simultaneously (a) locks `Layout`/content-column to
   `h-screen flex flex-col overflow-hidden` and (b) skips rendering the footer. Extending
   that same condition to the Timeline list route (exact match `pathname === '/timeline'`,
   not `startsWith`, since `/timeline/:id` — `TimelineEntry.jsx` — is a normal scrolling
   page with real fixed-pixel-height inner panels, not a full-viewport workspace) closes
   both the "quote overlap" and "header scrolls off-screen with entries" symptoms at once,
   because they share the same root cause.

## Key Concepts

- **Fixed-position escape hatch**: any `position: fixed` element ignores an ancestor's
  `overflow: hidden` UNLESS that ancestor (or one between it and the fixed element) has
  a `transform`, `filter`, `perspective`, or `will-change` property — none of which are
  present here, so the composer genuinely escapes Timeline's own box.
- **Route-level layout lock mismatch**: a page component can internally assume
  "I am the whole viewport" while its parent router/layout never actually enforces
  that assumption for that specific route. The bug only manifests when BOTH sides
  disagree — Timeline's own CSS assumes lock, App.jsx's Layout doesn't provide it.

## Architecture / Mechanism

```
App.jsx Layout
 ├─ isAgents = pathname.startsWith('/chat')   // only /chat gets the lock
 ├─ outer div: isAgents ? 'h-screen overflow-hidden' : 'min-h-screen'
 ├─ content column: isAgents ? 'h-screen flex flex-col overflow-hidden' : ''
 ├─ <main>{isAgents ? overflow-hidden flex-1 : normal scrollable}</main>
 │    └─ <Route path="/timeline" element={<Timeline/>} />
 │         └─ Timeline's own root div: height:100vh; overflow:hidden  ← assumes lock
 │              └─ composer: position:fixed; bottom:0                ← escapes to viewport
 └─ {!isAgents && <footer>…quote…</footer>}    // footer renders on /timeline too
```

## Implications for Jengo

- When reviewing a mobile-overlap bug where the overlapping element is `position: fixed`,
  don't stop at the page component the task names — grep the WHOLE app shell
  (`App.jsx`/`Layout.jsx`/root layout) for how it treats scroll/viewport locking per
  route, and check whether the affected route matches an existing "fixed workspace"
  pattern used elsewhere in the same codebase (e.g. Chat here). The fix is very often
  "extend an existing route condition" rather than new CSS in the leaf page.
- Never trust a task's own `grep -n "<quote text>" <file>` pointer as fact — run it
  yourself against the actual PR branch before writing the review. It can point at the
  wrong file entirely; the previous human triager likely searched by eye in the browser
  DOM, not by reading source.
- `startsWith(path)` route matching used for a layout lock is a foot-gun once a page
  has sub-routes with different scroll needs (`/timeline` full-viewport list vs.
  `/timeline/:id` normal scrolling detail page) — recommend exact-match conditions for
  workspace-style locks, never prefix match, unless every sub-route genuinely shares
  the same layout assumption.

## Connections to Existing Knowledge

- Complements the review-protocol's "CONSUMER-JS TRACING CHECK" pattern (verify the
  actual render/consumer path, not the field/string you were told to check) — here it's
  "verify the actual FILE the string lives in, not the file the task's own notes named."
- Same repo, same page (`Timeline.jsx`) as prior `869e68kz7`/`869e9a89w` fixed-position
  composer work (see the comment at `Timeline.jsx:30-32`) — the composer's sidebar-offset
  tracking was already a known fragile spot because it's `position: fixed` and can't
  inherit layout via normal flow; this is the same fragility class, different symptom.

## Actionable Takeaways

- Implementer for task 869ea1dek should extend `isAgents`-style handling in `App.jsx`
  to `/timeline` (exact match) rather than patching only `Timeline.jsx`'s CSS in isolation.
- Add `position: sticky; top: 0` to Timeline's own header block regardless, as
  defense-in-depth against iOS Safari's 100vh/URL-bar collapse quirk even once the
  App.jsx-level fix is in place.

## Update 2026-07-29 (implementation + verification round)

Implemented exactly as prescribed above (PR #724, same branch,
`isAgents` → `isFixedWorkspace`, exact-match `/timeline`). One thing worth recording
that this review comment couldn't have known without running the app:

- **The task text framed all of v2 as "mobile only — desktop stays as it is," but that
  framing was empirically wrong for items 1/3.** A `position: fixed` composer overlapping
  a body-scrolled-into footer is not a mobile-viewport phenomenon — it's a body-scroll
  phenomenon, which can happen at any viewport width once there's enough content to make
  `main`'s natural height (Timeline's 100vh box + `py-8` padding + the footer) exceed the
  window height. Before implementing, a throwaway Playwright script (chromium, mocked
  `/api/timeline/*`, scroll-to-bottom + bounding-box overlap check) proved the identical
  overlap existed at 1440×900 pre-fix, not just 375-390px. The human tester simply
  never scrolled far enough on desktop to notice it, or had too few entries loaded.
  **Lesson: when a task explicitly scopes a fix to "mobile only," and the root cause is a
  layout/scroll mechanism rather than a breakpoint-conditional style, measure the "unaffected"
  scope too before trusting the task's own boundary — a CSS overflow/position bug rarely
  respects a viewport-width line the bug report drew from where someone happened to test.**
  This generalizes past this one task: any `position: fixed`-over-scrollable-body bug should
  be assumed viewport-width-independent until measured otherwise.
- Post-fix verification used the same before/after Playwright harness (16 checks: body-scroll
  lock, no horizontal scroll, 2-col grid via computed `grid-template-columns`, sticky header
  position-stable after scrolling the *inner* container, quote absent from DOM rather than
  sliced) at both 390px and 1440px — full pass, `npm run build` clean, 434/434 tests
  (1 pre-existing unrelated flake, passes clean on rerun).
