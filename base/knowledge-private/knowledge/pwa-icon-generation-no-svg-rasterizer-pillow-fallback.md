---
title: No SVG-to-PNG rasterizer on this dev server — redraw simple brand marks with Pillow instead
source: JengoWork task 1654 (Maa Ride / a client-ride), PWA manifest implementation, 2026-09-07
type: discovery
date_integrated: 2026-09-07
tags: [pwa, icons, playwright-alternative, pillow, image-generation, dev-server-tooling]
relevance_to_jengo: any future task needing PNG app icons (PWA manifest, favicons, app store assets) generated from an existing SVG brand mark
---

# No SVG rasterizer on this host — use Pillow to redraw simple marks

## Core Claims
1. This dev server has no SVG-to-PNG rasterizer available: `cairosvg` is not
   an installed Python module, and none of `rsvg-convert`, `inkscape` exist
   on `$PATH`. `python3` also does not exist as a command — only `python`
   (this trips up any snippet copy-pasted assuming `python3`).
2. Pillow (`PIL`) IS pre-installed (confirmed v12.2.0) with zero setup, and
   is sufficient for generating PWA/app icons from a simple existing brand
   mark (a flat-color logo made of basic shapes — circles, rounded
   rectangles, polygons) by redrawing it programmatically with
   `PIL.ImageDraw` rather than trying to rasterize the source SVG file
   directly.
3. For a maskable PWA icon specifically, centering matters and is easy to
   get subtly wrong: computing an offset relative to the shape's *top* edge
   (e.g. `cy_offset = size * 0.06`) produces a mark that sits noticeably
   off-center within the safe zone. The correct approach is to compute the
   shape's own vertical midpoint from its known bounding box (`(top_y +
   bottom_y) / 2`) and solve for the offset that maps that midpoint to the
   canvas center (`size / 2`) — verified visually by reading the generated
   PNG back with the `Read` tool before shipping it.

## Architecture / Mechanism
Given an existing `icon.svg` built from simple primitives (e.g. a rounded
square background + a teardrop pin + an inner circle "hole"), the fastest
path to real PNG icons (192, 512, maskable-512, apple-touch-icon) without
any rasterizer dependency:
1. Read the SVG's own path/shape coordinates (viewBox units).
2. Write a short one-off Python script using `PIL.Image` +
   `PIL.ImageDraw.rounded_rectangle`/`ellipse`/`polygon` that redraws the
   same shapes at each target pixel size, scaling viewBox-unit coordinates
   by `size / viewbox_size`.
3. For the maskable variant: no rounded corners (full-bleed background,
   since OS launchers apply their own circle/squircle mask), and centre the
   mark using the bounding-box-midpoint method above rather than eyeballing
   an offset.
4. For `apple-touch-icon.png`: also no rounded corners and no transparency
   — iOS renders transparent pixels as black and applies its own rounding,
   so a flat, fully opaque square is correct input.
5. Delete the throwaway generator script after running it — it's a one-off
   tool, not part of the shipped app, and doesn't belong in the PR diff.

## Implications for Jengo
- Don't reach for `WebFetch`/an external icon generator service, or block
  on "no image tooling available," when a task needs simple PNG app icons
  derived from an existing flat-shape SVG mark — Pillow handles this
  entirely locally and the whole exercise takes a few minutes.
- Always visually verify a generated icon (read the PNG back with the
  `Read` tool) before shipping, especially the maskable variant — text
  reasoning about coordinate math is not a substitute for looking at the
  actual centering.

## Connections to Existing Knowledge
- `headless-orchestration-no-browser-mcp-transient-playwright-install.md` —
  same shape of finding (a capability assumed missing is actually already
  available locally on this host, just not the tool you first reached for).

## Actionable Takeaways
- Check `python -c "import PIL"` before assuming icon generation needs a
  rasterizer or an external service.
- For maskable icons, always compute the centering offset from the shape's
  bounding-box midpoint, not an eyeballed top-anchored offset.
