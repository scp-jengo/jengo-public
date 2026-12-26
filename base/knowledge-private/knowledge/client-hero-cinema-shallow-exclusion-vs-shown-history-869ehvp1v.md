---
name: a client-hero-cinema-shallow-exclusion-vs-shown-history-869ehvp1v
title: Hero Cinema slider excludes only the last-shown item, not a full shown-history set
---

# Hero Cinema slider excludes only the last-shown item, not a full shown-history set

## Core Claims
1. A randomized rotation component can look correct ("it doesn't show the exact same thing twice in a row") while still violating a "don't repeat until everything has been shown" requirement, because those are two different exclusion strategies with very different code.
2. A "Previous" button on a randomized rotator that calls the same `activate()`/pick function used for "Next" is not really a back button — it produces a fresh random pick, not the item the user actually saw before. Real "back" behavior requires tracked history, not directional re-randomization.
3. a client-platform's homepage Hero Cinema slider has this exact gap, in BOTH of its dual-render-owner implementations.

## Key Concepts
- **Shallow exclusion**: `pickFeature(frameIdx, excludeUrl)` in both `wordpress/react-frontend/src/hooks/useHeroCinema.ts` and its vanilla-JS twin `wordpress/theme/assets/js/main.js` (`initHeroCinema`) filters candidates by `p.u !== excludeUrl`, where `excludeUrl` is only the single currently-displayed item's URL for that frame slot. This prevents immediate back-to-back repeats but does nothing to prevent an item reappearing on the very next-but-one rotation.
- **Full shown-history exclusion**: what the ticket (869ehvp1v) actually wants — track every item shown per pool during the page visit, always pick from the not-yet-shown remainder, and only reset the shown set once the whole pool has been exhausted.
- **Directional re-randomization vs. real back-navigation**: `goPrev`/`goNext` both call `manualNav(currentRef.current ± 1)` → `activate()`, which re-runs `pickFeature` every time a frame slot is revisited (`shownRef.current[next]` is already `true` after the first visit, so it always re-picks). There is no stored "what did I show at this position last" — going "back" is functionally identical to going "forward," both from the user's perspective and the code's.

## Architecture / Mechanism
This repo already has a documented dual-render-owner convention (`a client-homepage-2026-08-10-review-batch-and-dual-render-sync.md`): the homepage renders server-side via `wordpress/theme/front-page.php` + `wordpress/theme/assets/js/main.js` on first/direct load, and client-side via `wordpress/react-frontend/src/pages/HomePage.tsx` + `useHeroCinema.ts` once React has hydrated/taken over navigation (guarded by `data-bi-react-owned` so both never run at once). Any behavior fix to the Hero Cinema rotation logic must land in both `pickFeature` implementations or the two render paths will visibly diverge again — same failure class that caused 869egycnn (slider missing after in-app nav) after PR #904.

## Implications for Jengo
- When refining or reviewing a "randomized carousel doesn't feel random enough" / "repeats too soon" / "back button is broken" ticket on any repo, check the exclusion strategy specifically: does it exclude only the last item, or a running shown-set? These read as the same bug from a user report but need structurally different fixes.
- A "Previous"/"back" control on a component that regenerates its content via `Math.random()` on every navigation call is a strong signal the control was wired for a *positional* rotator (frames/slides) but the *content* within each position is independently randomized — the fix for "back doesn't work" is state (a shown-history array/set), not a different random-pick call.
- Checked the repo's other slider components (`CategorySlider`, `TypeSlider`, `UitvoeringSlider`, `VariantSlider`, `GallerySlider`, `useCardSlider`) for the same shape — none of them use `Math.random()` at all, they're plain scroll-carousels. This shallow-exclusion bug is currently isolated to Hero Cinema's two implementations, not a repo-wide pattern.

## Connections to Existing Knowledge
- `a client-homepage-2026-08-10-review-batch-and-dual-render-sync.md` (dual-render-owner convention this fix must follow)
- `refinement-static-map-key-mismatch-wp-image-fallback.md` and siblings (#16-#22 in clickup-refinement.md pitfalls) — a related but distinct family of "wrong image shown" bugs on this same repo; this one is about *rotation fairness*, not wrong-asset-selection.

## Actionable Takeaways
- Future refinement/implementation on this ticket (869ehvp1v): the fix is a shown-history `Set`/array per pool (keyed by frame index), checked before falling back to the full pool on exhaustion, applied identically to `useHeroCinema.ts` and `main.js`'s `initHeroCinema`. No backend/PHP data-shape change needed — this is client-side rotation-state only.
- When any future ticket describes "avoid repeating X until all have been shown" against a component using `Math.random()`, treat "excludes only the last pick" as the default wrong implementation to check for first.
