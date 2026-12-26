---
id: favicon-svg-only-insufficient
domain: favicon
---
# Favicon: SVG-only is insufficient for "real" branding

**Pattern observed:** Task 869cfhegx went through three rounds of "still see the
Vite logo" after two PRs (#186, #304) both shipped only an SVG favicon. The
automated integration tests kept reporting PASS because `index.html` no longer
referenced `vite.svg`, but the user's lived experience was unchanged.

## Why SVG-only fails even when the HTML is correct

1. **Browser favicon cache is keyed on path, not HTML content.** If a user ever
   loaded the site when `/vite.svg` was the link target, Chrome/Firefox/Edge
   keep that cached icon for the origin and do not always refetch when only the
   HTML link changes. Replacing the SVG at the same path doesn't force a miss.
2. **Windows taskbar, pinned-site tiles, and some Chromium contexts ignore SVG
   favicons entirely** and look for `/favicon.ico`. If no ICO exists at the root
   path, the OS falls back to a cached or synthesized icon — often the old one.
3. **iOS home-screen icons** require `apple-touch-icon.png` (PNG, not SVG). iOS
   will silently ignore `apple-touch-icon.svg` on many versions and substitute a
   screenshot thumbnail.
4. **PWA installers** (Android/Chrome, Edge install button) require `any` +
   `maskable` PNGs at 192 and 512. An SVG-only manifest installs a PWA with a
   broken/fallback icon.

## The fix that sticks

Ship the **full raster set** generated from a master SVG. Minimum viable bundle:

| File | Purpose |
|---|---|
| `favicon.ico` | multi-res (16+32), Windows + legacy + many OS-level surfaces |
| `favicon-16.png`, `favicon-32.png` | Chromium/Firefox tab icons |
| `favicon-192.png`, `favicon-512.png` | Android PWA / manifest |
| `apple-touch-icon.png` (180×180) | iOS home screen |
| `favicon.svg` | modern scalable fallback |

And link order in `<head>` should put `.ico` first so Windows grabs it:

```html
<link rel="icon" type="image/x-icon" href="/favicon.ico" />
<link rel="icon" type="image/png" sizes="32x32" href="/favicon-32.png" />
<link rel="icon" type="image/png" sizes="192x192" href="/favicon-192.png" />
<link rel="icon" type="image/svg+xml" href="/favicon.svg" />
<link rel="apple-touch-icon" sizes="180x180" href="/apple-touch-icon.png" />
```

## Tooling

Windows dev host has ImageMagick at `C:\Program Files\ImageMagick-7.1.2-Q16-HDRI\magick.exe`.
From a 512×512 master SVG:

```bash
magick -background none -density 600 favicon.svg -resize 512x512 favicon-512.png
magick favicon-512.png -resize 192x192 favicon-192.png
magick favicon-512.png -resize 180x180 apple-touch-icon.png
magick favicon-512.png -resize 32x32 favicon-32.png
magick favicon-512.png -resize 16x16 favicon-16.png
magick favicon-16.png favicon-32.png favicon.ico   # multi-res ICO
```

## Automated-test trap

"Integration test says PASS because `vite.svg` isn't referenced" is a false
negative for this class of bug. A more useful check would verify:
- `/favicon.ico` returns 200 with `Content-Type: image/x-icon` or `image/vnd.microsoft.icon`
- `apple-touch-icon.png` exists and is ≥180×180 PNG
- Manifest lists at least one 192 and one 512 PNG icon

## References

- Task 869cfhegx, PRs #186, #304, #456 (seo-god)
- See also: `default-branch-verification.md` for why testing against `main`
  instead of `develop` would have missed that the SVG fix was actually deployed.
