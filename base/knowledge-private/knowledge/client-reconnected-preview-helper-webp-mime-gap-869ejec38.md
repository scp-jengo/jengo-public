---
title: Reconnecting an orphaned preview/downscale helper to a new call site doesn't check the new site's actual file format
source: a client-platform PR #1106, task 869ejec38 (round 3 review)
type: pattern
date_integrated: 2026-08-18
tags: [code-review, a client-platform, wordpress, php, image-processing, orphaned-code, mime-type, webp]
relevance_to_jengo: adds a concrete, live-verified instance to the review checklist's family of "shared helper reused for a new purpose without covering the new case" bugs (SHARED-SNAPSHOT-REUSE-FOR-NEW-PURPOSE, TWIN-ENTITY-EDITOR-ASYMMETRIC-FIX) — this time the "new case" is a file MIME type, not a data field.
---

# Reconnected preview helper silently no-ops on the exact files it's now fed

## Core Claims

1. A PR that re-wires a previously-orphaned helper function to a new call site is making an implicit claim: "this helper's existing logic already covers what the new call site needs." That claim is worth verifying, not inheriting — especially when the helper does format-specific decoding (image MIME types, file extensions, encodings).
2. `bi_cached_image_preview_rel()` (a client-platform theme `functions.php`) only handles `image/jpeg` and `image/png` in its decode switch. It was written for admin-uploaded local files (real jpg/png), and was orphaned by an earlier PR (#1095) that switched the Wikimedia remote-image cache to a `.webp`-only pipeline (`bi_remote_paths()` hardcodes a `.webp` extension; `bi_build_remote_webp()`/`bi_write_webp_variant()` always write webp).
3. PR #1106 reconnected `bi_cached_image_preview_rel()` specifically to `bi_remote_image_async()`'s already-cached branch — the ONE call path that always feeds it `.webp` files. `getimagesize()` on a real webp file returns `mime => "image/webp"` (verified live, no GD required — this is core PHP's file-signature sniffing, independent of the GD extension). The function's mime switch has no webp case, so every call through this path hits the `else` branch, logs "unsupported mime 'image/webp'", and returns the oversized file **completely unchanged** — the downscaled-preview mechanism the PR's own commit message claims to have "reconnected" can never actually fire.
4. Two sibling functions in the exact same file (`bi_write_webp_variant()` at the time, and a `bi_write_webp_crop()`-equivalent) already have a correct `case 'image/webp': $src = @imagecreatefromwebp($src_abs); break;` branch — the codebase's own established pattern for this was sitting right there, just not copied into the reconnected function.

## Key Concepts

- **Orphaned-helper reconnection ≠ verified reconnection.** "Defined but never called" and "called but produces nothing when called" are both effectively dead code — a PR that fixes the first without checking the second hasn't actually shipped the feature.
- **MIME/format checks are a silent-no-op class of bug, not a crash.** The `else` branch here doesn't throw — it logs a failure entry and returns the input unchanged. No test that only checks "did it error" or "did the file get served" (an oversized webp still gets served, just not downscaled) will catch this. Only a test that asserts the OUTPUT is actually the downscaled `-preview.jpg` variant (not the original file) catches it.

## Verification method used (no browser, no live WordPress needed)

1. Confirmed `getimagesize()`'s webp mime detection is real core-PHP behavior (not GD-dependent) by downloading a genuine small webp sample and running `getimagesize()` on it locally — `mime => "image/webp"`, with no `gd` module loaded.
2. Built an oversized (>1.2MB) real webp file by padding a genuine webp sample with trailing zero bytes past the function's own `$max_bytes = 1200000` threshold. (getimagesize()'s webp signature check only reads the RIFF/VP8 header, so trailing garbage after the valid image data doesn't break format detection — confirmed by testing.)
3. Extracted the target function's body verbatim into a throwaway harness PHP script, stubbed the ~3 WP functions it calls (`apply_filters`, `bi_log_image_failure`, `trailingslashit`), and ran it against the oversized webp file to prove which branch fires and what it returns.
4. Cross-checked against the actual production call site (`bi_remote_image_async()`) and the actual file-path builder (`bi_remote_paths()`) to confirm the file it's fed is unconditionally `.webp` — not a hypothetical, the ONLY format this call site can ever produce.

This is the same "extract the real function + stub WP + run it" technique already documented in `headless-verify-gd-image-pipeline-via-cli-extension-flag-plus-eval-extraction.md`, but doesn't even need the GD extension loaded, since the bug fires before any GD call — `getimagesize()`'s mime detection is enough to prove the branch taken.

## Implications for Jengo

- When reviewing a PR whose stated purpose is "reconnect this orphaned helper to call site X", always: (a) find the helper's own format/type assumptions (mime switches, file-extension regexes, decode function names), (b) find call site X's own file-producing code to determine what format it ACTUALLY produces, (c) confirm they match. Do not accept "the function already existed and worked before" as proof it works for the NEW format the new call site feeds it.
- When a PR's own commit message claims "confirmed the X path with a synthetic test", check whether that synthetic test exercised the REAL production entry point or a hand-picked input (e.g. a raw jpg fed directly to the helper) that happens to route around the exact gap the reconnection was supposed to close. This is a MIME/format-specific variant of the `PRIOR-VERIFICATION-CLAIM'S OWN GROUND TRUTH NEVER RE-DERIVED` pattern.
- `getimagesize()` mime-sniffing works without the `gd` PHP extension loaded — useful for a fast, GD-independent sanity check of image-handling logic during review when the local CLI (like this host's `C:\Tools\php85\php.exe`) doesn't have `ext-gd` compiled in.

## Connections to Existing Knowledge

- [[review-twin-entity-editor-asymmetric-fix-869ehd33g]] — same shape (a fix landing correctly on one twin/path, silently absent on the sibling path) but for a *field*, not a *file format*.
- [[headless-verify-gd-image-pipeline-via-cli-extension-flag-plus-eval-extraction]] — the verification technique this reuses (extract real function, stub WP, run against real GD-written images); this case shows the technique doesn't even need GD when the bug is in the pre-GD mime dispatch.
- [[a client-wikimedia-cache-869ejec38-round2-pr1106-disable-wp-cron-root-cause]] (project memory) — the wp-cron half of this same PR, which IS correct and live-verified; this doc covers only the second, independently-broken half of the same PR.

## Actionable Takeaway

Filed as a CHANGES REQUESTED finding on PR #1106 (task 869ejec38) rather than approving with a follow-up note — this is a direct, explicit "Done when" acceptance-criterion item for the task ("a cached source image over the existing size threshold is served as a downscaled preview"), the fix is a trivial one-line addition (`case 'image/webp': $src = @imagecreatefromwebp($local_abs); break;`, mirroring the two sibling functions), and letting it merge unflagged risked a third round of "testing failed" from the human tester on this same task (which already bounced once from PR #1095's wp-cron gap).
