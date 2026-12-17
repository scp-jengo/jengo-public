---
title: Favicon: SVG-only is insufficient for real branding
type: pattern
tags: [favicon, pwa, branding, caching, testing]
---

# Favicon: SVG-only is insufficient

A "still see the old logo" ticket went through three rounds after two PRs shipped only an SVG favicon. Automated integration tests kept passing because the HTML no longer referenced the old file, while the user's experience was unchanged.

## Why SVG-only fails even when the HTML is correct

1. Browser favicon caches are keyed on path, not on HTML content. Replacing the file at the same path, or only changing the link, does not always force a refetch.
2. Windows taskbar and pinned-site tiles, and some Chromium contexts, ignore SVG favicons and look for `/favicon.ico`.
3. iOS home-screen icons need a PNG `apple-touch-icon`; an SVG is silently ignored on many versions.
4. PWA installers need `any` and `maskable` PNGs at 192 and 512.

## Fix: ship the full raster set from a master SVG

| File | Purpose |
|---|---|
| `favicon.ico` (16+32) | Windows, legacy, OS-level surfaces |
| `favicon-16.png`, `favicon-32.png` | tab icons |
| `favicon-192.png`, `favicon-512.png` | Android and manifest |
| `apple-touch-icon.png` (180x180) | iOS |
| `favicon.svg` | modern scalable fallback |

Put `.ico` first in `<head>` so Windows picks it up:

```html
<link rel="icon" type="image/x-icon" href="/favicon.ico" />
<link rel="icon" type="image/png" sizes="32x32" href="/favicon-32.png" />
<link rel="icon" type="image/png" sizes="192x192" href="/favicon-192.png" />
<link rel="icon" type="image/svg+xml" href="/favicon.svg" />
<link rel="apple-touch-icon" sizes="180x180" href="/apple-touch-icon.png" />
```

Generate with ImageMagick: render the SVG to a 512px PNG, resize to 192, 180, 32 and 16, then combine the small ones into a multi-resolution ICO.

## Test trap

"Old file no longer referenced" is a false negative. Check that `/favicon.ico` returns 200 with an icon content type, that `apple-touch-icon.png` is a PNG of at least 180x180, and that the manifest lists a 192 and a 512 PNG.
