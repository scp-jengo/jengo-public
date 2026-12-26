---
title: SPA same-path soft-nav click is a silent no-op when useEffect deps are unchanged primitives
source: ClickUp task 869ervwz0 refinement, a client Insights
type: discovery
date_integrated: 2026-08-31
tags: [react-router, soft-nav, useEffect, playwright, a client-platform]
relevance_to_jengo: recurring class of bug across every react-router-dom soft-nav SPA in the Jengo project portfolio (a client-platform confirmed; same pattern is plausible anywhere a "home link" or "same-page nav" click is intercepted for client-side routing)
---

# SPA same-path soft-nav click is a silent no-op when useEffect deps are unchanged primitives

## Core Claims
1. A global link-click interceptor that soft-navigates same-origin anchor clicks (common in a hybrid PHP+React "soft nav" architecture) can end up intercepting a click whose destination path is IDENTICAL to the current path — e.g. clicking the site logo (href="/") while already on "/".
2. If the resulting `navigate()` call is handled by a `useEffect(() => { ... }, [location.pathname, location.search])`, and the destination pathname/search are string-identical to the current ones, **the effect callback does not re-run** — `useEffect` compares dependency arrays with `Object.is` per element, and two equal string primitives are `Object.is`-equal regardless of the `location` object's identity/key changing underneath.
3. Net result: the click's `e.preventDefault()` blocks the browser's own natural full navigation (which would have reloaded the page and reset scroll), but the app's own re-sync logic (scroll-to-top, content refresh) never fires either — the click becomes a complete no-op with no visible symptom pointing at the cause.
4. Confirmed root cause of a client Insights bug report 869ervwz0 ("scrolled down, click logo, slider disappeared" + "mobile logo doesn't scroll to top"): both complaints are the SAME bug — clicking the logo while already on the homepage does nothing at all, so a user scrolled past the hero slider just stays stuck below it and perceives the slider as "gone".

## Key Concepts
- **Soft-nav home-path guard asymmetry**: `a client-platform`'s `isSoftNavEligible()` (wordpress/react-frontend/src/router/pageSwap.ts) only excludes a home-destination click from interception when the CURRENT page is not home. It has no symmetric exclusion for "destination equals current path", so a same-page click still gets intercepted.
- **useEffect primitive-dependency blindness**: this is the same underlying React mechanic documented elsewhere for `page.evaluate("window.X=...")` not reaching module-scope `let`/`const` — a different manifestation (effect dependency arrays) of "React/JS state changes that don't produce the reference/identity change a downstream consumer is watching for" silently no-op.

## Architecture / Mechanism
`GlobalLinkInterceptor` → `prepareSoftNav()` → `navigate(pathname+search+hash)` → `RouteContentSync`'s `useEffect(..., [location.pathname, location.search])`. When pathname/search are unchanged, the effect (which does the fetch+swap AND `window.scrollTo(0,0)`) never re-runs, even though `useLocation()` did return a new object.

## Implications for Jengo
Any react-router-dom soft-nav codebase Jengo touches should be checked for this exact class of gap whenever a "logo click" / "same-page nav" bug is reported: grep the route-sync effect's dependency array and check whether it depends on primitive path/search strings rather than the location object's `key`, AND check whether the click-interception eligibility logic has a same-path exclusion. Fix is either (a) exclude same-path clicks from interception entirely (let the browser do its natural full nav), or (b) explicitly scroll-to-top / re-sync when destination path equals current path.

## Connections to Existing Knowledge
- `jengo-knowledge-private/knowledge/a client-test-server-ipv4-blocked-ipv6-works-plus-rest-meta-registration-gap.md` — reused the IPv4-blocked/IPv6-works fact, extended here with the Playwright-specific technique below.
- `jengo-knowledge-private/knowledge/headless-verify-inline-theme-script-anchor-extraction-plus-playwright-autoscroll-869erfxub.md` — same repo, same general bug class (soft-nav scroll-position handling), different specific mechanism.
- `jengo-knowledge-private/knowledge/playwright-window-assign-does-not-reach-top-level-let-const-script-var.md` — same family of "state changed but the thing watching for it didn't notice" bug.

## Actionable Takeaways
- **Playwright + IPv4-blocked test host**: `curl --resolve` doesn't help a `chromium.launch()`'d browser. Use `chromium.launch({ args: ['--host-resolver-rules=MAP <host> [<ipv6>]'] })` to pin the same IPv6 address Playwright's own network stack should resolve to.
- **Playwright click on a fixed/sticky-position nav element after a manual `window.scrollTo()`**: `locator.click()` (even with `force: true`) can still throw "Element is outside of the viewport" because Playwright's own scroll-into-view logic and the app's fixed positioning fight each other. Use `locator.dispatchEvent('click', { button: 0 })` to fire a real click event without Playwright's actionability/geometry checks — fine for exercising app JS logic (not for genuine-user-gesture pixel testing).
- Refinement-time investigation (not just implementation-time) benefits from a quick real-browser live verification before drafting Done-when criteria — it turned two vaguely-described symptoms into one precisely-diagnosed root cause and a tight, testable spec.
