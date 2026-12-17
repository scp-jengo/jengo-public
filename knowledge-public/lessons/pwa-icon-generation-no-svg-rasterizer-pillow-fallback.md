---
title: No SVG-to-PNG rasterizer available: redraw simple brand marks with Pillow
type: pattern
---

# No SVG-to-PNG rasterizer available: redraw simple brand marks with Pillow

When a build host has no SVG rasterizer (no `cairosvg`, `rsvg-convert` or `inkscape`) but has Pillow, PWA and app icons from a flat-shape SVG mark can be produced by redrawing the shapes with `PIL.ImageDraw` at each size (192, 512, maskable 512, apple-touch-icon), scaling viewBox coordinates by `size / viewbox_size`. Check `python -c "import PIL"` before assuming you need an external service.

Details:
- Maskable icon: full-bleed background with no rounded corners (the OS applies its own mask), and a mark centred by computing the shape's own vertical midpoint from its bounding box and solving for the offset that maps it to `size / 2`. A top-anchored eyeballed offset looks subtly off-centre.
- apple-touch-icon: opaque square, no rounded corners and no transparency (iOS renders transparent pixels black and rounds itself).
- Read the generated PNG back and look at it before shipping, especially the maskable variant.
- Delete the throwaway generator script afterwards; it does not belong in the PR diff.
- On some hosts only `python` exists, not `python3`.
