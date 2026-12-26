# CSS `grayscale()` desaturates a logo, it does not turn it white — use `brightness(0) invert(1)`

## Context
a client Insights task 869egbvqh: add a "Powered by a client project" mention to the site
footer. PR #981 shipped the original green a client project wordmark PNG with
`filter: grayscale(1) opacity(.6)` to keep it "subtle" against the site's dark
(`--bg-hsl: 220 45% 6%`) footer. the owner's testing-failed feedback: "the a client project
logo must be in white ... the height needs to be reasonable". A round-2 fix (PR #1056)
was needed purely to get the color and size right.

## The mistake
`grayscale(1)` converts a colored image to shades of gray — it does **not** make it
white. A green-on-transparent PNG run through `grayscale(1) opacity(.6)` still reads as
a muted gray-green blob, not a clean white logo. This is an easy mistake when the goal
is described as "subtle" — opacity alone reads as "subtle-and-still-colored", not
"subtle-and-monochrome", and grayscale is often reached for as a shorthand for
"desaturate/mute" without checking it actually satisfies a literal "must be white" ask.

## The fix
For a transparent-background PNG/SVG where every opaque pixel should render pure white
regardless of source color, use:
```css
filter: brightness(0) invert(1);
```
`brightness(0)` drives every opaque pixel to black while preserving the alpha channel;
`invert(1)` flips black to white. Control subtlety via `opacity` separately (e.g.
`opacity: .55` default, `opacity: 1` on hover/focus), not via the color filter.

## Also check size expectations literally
The same round also required bumping display height from 15px to 28px. "Reasonable
height for a displayed logo of the developing company" was a literal size complaint —
15px reads as a favicon-sized afterthought, not a company logo. When a task explicitly
frames something as a company/partner logo, size it closer to other real UI logo
instances in the codebase (this site's own brand wordmark is ~24px/1.5rem) rather than
defaulting to the smallest size that still reads as legible.

## Implications for Jengo
When implementing "add company/partner logo, subtle but recognizable" requests:
- Reach for `brightness(0) invert(1)` (or the equivalent `invert(1)` alone for a
  black-on-transparent source) when the requirement says the logo itself must be a solid
  color (white, black) — `grayscale()`/`sepia()` only desaturates/recolors within the
  image's existing tonal range, it never flattens to a single solid color.
- Treat "subtle" as an opacity/contrast lever, not a color-fidelity lever — don't let a
  desaturation filter silently stand in for a literal white/black colorway.

## Connections
- [[a client-css-only-fix-covers-both-homepage-render-owners]]
- [[raster-logo-multitone-recolor-nearest-color-classification-1583]] — the multi-target-color
  sibling case (3+ independent colors), where a single CSS filter chain can't work at all and a
  pixel-classification pass in Pillow is needed instead.
