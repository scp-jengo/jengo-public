---
title: Recolor a multi-tone raster logo into new theme-token colors via nearest-reference-color pixel classification
source: JengoWork task 1583 (owner-wp-theme, PR #20)
type: technique
date_integrated: 2026-09-17
tags: [image-processing, design-assets, dark-mode, light-mode, pillow, css]
relevance_to_jengo: reusable whenever a task supplies a flattened raster (PNG) logo/wordmark that needs a second color variant and no vector source exists
---

# Recolor a multi-tone raster logo via nearest-reference-color classification

## Core Claims
1. A single CSS filter chain (`grayscale`, `brightness(0) invert(1)`, `hue-rotate`, etc.) can only
   ever produce ONE output hue relationship from the source image — it cannot map three distinct
   source colors (e.g. near-white text, orange accent, grey tagline) to three unrelated target
   colors in one pass. See [[css-grayscale-filter-does-not-produce-white-logo-869egbvqh]] for the
   single-color case; this doc covers the multi-color case that filter techniques structurally
   cannot solve.
2. When no vector/source-of-truth file exists (only a flattened, anti-aliased PNG export), the
   correct tool is a one-off pixel classification pass in Pillow/numpy, not a design app.
3. Classifying each opaque pixel by NEAREST EUCLIDEAN DISTANCE (in RGB space) to a small set of
   known reference colors, then overwriting RGB with the matching TARGET color while leaving the
   original ALPHA channel untouched, produces a clean recolor that preserves all anti-aliasing —
   because alpha (coverage) and hue are independent channels, and only hue needs to change.

## Key Concepts
- **Reference color**: the original/observed RGB value of one visually-distinct region of the
  source image (sampled from an interior, high-alpha pixel — not an edge/anti-aliased pixel).
- **Target color**: the destination color for that region (e.g. a CSS custom-property hex value).
- **Classification, not thresholding**: with 3+ well-separated reference colors, nearest-distance
  classification is robust even though it's a crude method — edge/anti-aliased pixels near 0 alpha
  may misclassify, but this is invisible in the output since they contribute almost nothing to the
  final composited image.

## Mechanism
```python
from PIL import Image
import numpy as np

arr = np.array(img.convert('RGBA')).astype(np.int32)
rgb, alpha = arr[:,:,:3], arr[:,:,3]
refs = np.array([ref_color_1, ref_color_2, ref_color_3])  # sampled from source
flat = rgb.reshape(-1,3)
dists = np.stack([np.sum((flat - r)**2, axis=1) for r in refs], axis=1)
cls = np.argmin(dists, axis=1).reshape(h, w)

out = np.zeros_like(arr, dtype=np.uint8)
for i, target in enumerate([target_1, target_2, target_3]):
    mask = (cls == i)
    out[mask, 0:3] = target
out[:,:,3] = alpha
Image.fromarray(out, 'RGBA').save(out_path)
```
Trim the transparent margin first via `img.getbbox()` + `.crop(bbox)` — this also gives a free,
exact aspect-ratio check if the task specifies one (task 1583's brief said "~3.7:1"; the trimmed
bbox came out to exactly 1920×521 = 3.686:1, confirming the brief was written against this same
asset).

## Implications for Jengo
- Before reaching for a CSS filter on a "make this logo work in light/dark mode" task, check
  whether the source has MORE than one meaningfully-different color region. One color (or a
  black/white target) → CSS filter. Two or more independent target colors → this pixel
  classification technique, done once, producing static pre-recolored PNG assets (cheaper at
  runtime than a filter, and exact — no filter-chain color drift).
- Sample reference colors from generously-interior, high-alpha pixels of the actual delivered
  asset, not assumed/typical values — task 1583's source PNG had already been designed using the
  exact same hex values as the site's dark-mode CSS tokens (`--ink`, `--accent`, `--ink2`), which
  was only discoverable by sampling actual pixels, not by reading the design brief's prose
  ("white/lavender", "orange", "grey mono").
- Always render a same-background-color composite preview (`Image.alpha_composite` onto a filled
  canvas matching the target mode's actual `--bg` token) before judging a transparent asset's
  colors — a light-mode recolor viewed on the tool's default white preview background looks
  broken/invisible even when correct, because dark ink on near-white canvas has low contrast in
  the *preview* tool, not in the real page.

## Connections to Existing Knowledge
- [[css-grayscale-filter-does-not-produce-white-logo-869egbvqh]] — the single-target-color sibling
  case, solved with a CSS filter instead of pixel classification.
- [[jengowork-attachment-download-url-trap-plus-orphaned-partial-refinement-1583]] — same task's
  earlier refinement pass; documents the attachment-download endpoint and the orphaned-refinement
  finding that led to this task being correctly re-scoped before implementation.

## Actionable Takeaways
- Keep the classification snippet above as a template for any future "recolor this flattened
  raster logo for a second theme mode" task — it generalizes to N reference colors, not just 3.
- When trimming+resizing for a stated aspect ratio, compute the actual bbox aspect first; a match
  to the brief's stated ratio is a strong signal you're working with the same asset the brief was
  written against (not a stale/wrong attachment).
