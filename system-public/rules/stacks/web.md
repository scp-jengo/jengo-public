# HTML / CSS — non-obvious rules

- **Only `transform` and `opacity` are compositor-only (GPU) properties.** Animating anything
  else — `width`, `height`, `top`, `left`, `margin`, `box-shadow` — forces the browser to
  re-run layout and/or paint on every frame, which visibly janks on lower-end devices. Animate
  position/size changes via `transform: translate()`/`scale()` instead of the raw layout
  properties wherever possible.
- **`z-index` only competes within the same stacking context.** An element with `z-index: 9999`
  can still render behind a sibling with a much lower `z-index` if an ancestor of the first
  element created its own new stacking context — `opacity < 1`, `transform`, `filter`, and
  `will-change` on an ancestor all silently create one, and once inside it a `z-index` can never
  escape to compete with elements outside that ancestor.
- **`box-sizing: content-box` is the default, and it's almost never what you want** — padding
  and border are added on top of the declared `width`/`height` instead of being included in it,
  so an element can silently overflow its intended box the moment padding is added. Reset to
  `box-sizing: border-box` globally.
- **Flexbox/Grid `gap` doesn't need edge-compensation the way margin-based spacing did** — a
  leftover `:first-child { margin-left: 0 }` / `:last-child { margin-right: 0 }` pair from an
  older margin-based layout is dead code once `gap` is in use, and can double-subtract spacing
  if left in.
- **`vh`/`vw` include the mobile browser's collapsible address bar inconsistently**, causing a
  visible layout jump as the page scrolls and the bar shows/hides. Use `dvh`/`svh`/`lvh` (the
  dynamic/small/large viewport units) for anything that needs to fill the actual visible
  viewport on mobile.
- **Specificity and source order both matter, and `!important` beats both.** A more specific
  selector loses to a less specific one declared later only if their specificity is equal;
  inline `style=""` attributes beat every selector except `!important`. When an override "isn't
  working," check computed specificity before assuming a source-order or caching problem.
