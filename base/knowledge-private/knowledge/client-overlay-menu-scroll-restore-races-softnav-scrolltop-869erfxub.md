# a client Insights: overlay-menu scroll-restore races soft-nav's scroll-to-top (869erfxub)

**Task:** 869erfxub (a client Insights, backlog → refined, 2026-08-29)
**Symptom reported:** "when im opening a page through the menu the site doesnt go back to the top of the page scrolling"

## Root cause (found during refinement, not yet fixed)

`wordpress/theme/header.php`'s fullscreen overlay menu locks background scroll on open:
`setOverlayOpen(true)` stores `bodyScrollLockY = window.scrollY` and pins the body with
`position:fixed` (`body.style.top = '-Ypx'`).

On close, `setOverlayOpen(false)` **always** restores to `bodyScrollLockY`, via a
`requestAnimationFrame`-deferred `window.scrollTo({top: bodyScrollLockY, ...})` (~line 303-305).
This is correct when the visitor dismisses the menu (Escape / shade-click / close button)
without navigating — they should land back exactly where they were.

But the same `setOverlayOpen(false)` also fires when a soft-nav completes (via the
`bi:content-swapped` listener, ~line 329 — added earlier for a different bug, 869ebn58p, to stop
the menu/search bar staying visually open after a client-side navigation). The soft-nav pipeline
(`wordpress/react-frontend/src/router/pageSwap.ts`, `syncChromeAfterSwap()`) already does a
**synchronous** `window.scrollTo(0, 0)` immediately before dispatching `bi:content-swapped`
(line 239). Because the menu-close restore is `requestAnimationFrame`-deferred, it runs one frame
*later* and overwrites the fresh page's scroll-to-top with the stale pre-open offset — so the new
page renders scrolled to wherever the visitor was on the *previous* page, not the top.

## Why this was easy to miss

Both call sites look individually correct — the scroll-to-top in `pageSwap.ts` and the
scroll-restore in `header.php` are each solving a real, separate problem. The bug only exists at
their intersection, and only on the *specific* path (menu open → click a link → soft-nav
completes → auto-close fires) since a normal non-menu link click never touches
`bodyScrollLockY` at all. `grep`-ing for "scroll" surfaces both sites immediately, but reading either
file in isolation looks fine — the race is only visible when tracing the actual event order
(`click → prepareSoftNav → navigate() → RouteContentSync effect → swapPageContent/mountOwnedContent
→ syncChromeAfterSwap: scrollTo(0,0) then dispatch bi:content-swapped → header.php listener:
setOverlayOpen(false) → rAF: scrollTo(bodyScrollLockY)`).

## Reusable pattern

When a component locks/restores scroll position around some UI state (a modal, an overlay menu,
a mobile nav) AND that same component listens for a "content changed" event to auto-close itself,
check whether the auto-close path reuses the *same* restore logic as the manual-dismiss path.
If a separate part of the system already reset scroll before that event fired, a deferred
(rAF/setTimeout) restore in the auto-close path silently wins the race and undoes it. Fix is to
have the auto-close path skip/zero the restore, not to remove the restore behavior outright — it's
still correct for manual dismissal.

## See also
[[a client-insights-stm-installed-but-theme-never-calls-it]] — same repo, same pattern of "the
plumbing exists but doesn't fire on the path a human actually triggers it from" (menu overlay
soft-nav closing convention, PublicRouter.tsx `RouteContentSync`, `pageSwap.ts`).
