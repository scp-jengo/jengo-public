---
name: a client-hero-photo-policy-vs-precedent-tension-3203
description: a client Insights hero-photo tasks can cite a "no external stock" Done-when that the actual converted-page precedent (About/BCC/Search) does not literally satisfy - read the mechanism, not just the class name, before assuming reuse is a clean copy-paste
metadata:
  type: project
---

Refining task 3203 (add a hero photo to the Contact page, matching the `.bdb-cat-hero` split-hero
already shipped on About/BCC/a client Collection/Search via task 3038 / PR #1353) surfaced a
tension between two pieces of established project policy that look compatible but aren't quite:

1. Tasks 3064/3076 established a sitewide policy of "own photos only, never external hot-links" -
   removing every runtime Wikimedia-fallback function.
2. The three pages that actually pioneered `.bdb-cat-hero` reuse (About, BCC, Search) still each
   hardcode a Wikimedia Commons source URL in their PHP template, via a helper called
   `bi_media_library_image($url, $title)` (`functions.php` ~line 886) - it sideloads the URL into
   the WP media library exactly once (cached via `_bi_source_url` postmeta), then always serves
   the local copy after that.

These are not actually contradictory once you read the mechanism: 3064/3076's policy targets
*runtime* external references (a `<img src="https://upload.wikimedia.org/...">` or a live
fallback call on every page load) - `bi_media_library_image()` makes exactly one network call,
ever, and the site never re-fetches from Wikimedia again. But a literal reading of a NEW ticket's
Done-when line like "no external stock, own uploaded assets" (as task 3203's did, citing
3064/3076) can look like it forbids the very pattern the majority of already-converted pages use.
The a client Collection page is the one outlier that never used this helper at all - it uses an
ACF field with a hardcoded checked-in theme asset (`assets/img/collections/*.jpg`) as fallback,
because the page needed a photo of one specific physical car, not generic period photography.

**Why:** A future refinement or implementation session on any "add/replace a hero photo" ticket
here could either (a) blindly copy the `bi_media_library_image()` pattern and get a fresh
Wikimedia URL past a reviewer who now expects the tightened policy, or (b) misread the tightened
policy as meaning the *existing* About/BCC/Search implementations are already non-compliant and
need retrofitting, which was never asked for and is out of scope for a single-page ticket.

**How to apply:** When a ticket's Done-when says "own uploaded assets, no external stock" for a
NEW hero photo, treat that as ruling out a *fresh* `bi_media_library_image()` call with a new
external URL - point instead at an existing WP media-library image or a checked-in asset file,
mirroring a client's ACF+bundled-asset approach rather than About/BCC/Search's helper. Don't
treat the existing Wikimedia-sourced pages as needing a retrofit unless a ticket explicitly asks
for that (it would be a much larger, separate scope: re-sourcing photos for 3 already-shipped
pages). State this distinction explicitly in the ticket's Technical notes so the implementer
doesn't reach for the more common precedent by default.

## Connections
- [[a client-hero-layout-audit-3038-reference-page-premise-wrong]] - the predecessor hero-inventory
  audit; NOW STALE on one point - it lists About/BCC/Collection as "bespoke one-off heroes",
  which was true when that ticket was refined but is no longer true as of task 3038 / PR #1353
  (merged, in `testing`). Search was also added to the shared-hero set in that same PR, beyond
  the original 3-page ask.
- [[a client-sitewide-photo-policy-resurrected-commit-3064]] - the "own photos only, never
  external hot-links" policy this note refines the interpretation of.
