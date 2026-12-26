---
title: Phantom cache directory — a cache-check function with no corresponding writer, anywhere
source: task 869ejec38 (a client Insights, bi_local_cached_remote_image / a client-type-cache)
type: pattern
date_integrated: 2026-08-17
tags: [caching, wordpress, dead-code, misdiagnosis, dry, verification]
relevance_to_jengo: recurring bug shape across the projects Jengo maintains — a "cache-check"
  function that looks correct in isolation but silently no-ops forever because nothing in the
  codebase ever writes to the directory it checks; easy to misdiagnose as an infra/permissions
  problem and spawn the wrong follow-up tasks
---

# Phantom cache directory — a cache-check function with no writer

## Core Claims

1. A function shaped like `if (file_exists($cache_path)) { return $cache_path; } return $original;`
   reads as a working cache — but it is only half a cache. If nothing anywhere in the codebase
   ever performs the write (`$cache_path` gets created), the function is a permanent, silent
   no-op: `$original` is returned forever, on every single call, on every environment.
2. This bug shape is unusually good at hiding. It doesn't throw, doesn't log by default, and the
   symptom it produces (full-size remote/uncached assets served on every request) is identical to
   several OTHER, more familiar bug shapes: directory permissions, a disabled cron, a
   quota/storage limit. Confirmed on a client Insights: the missing-writer bug was first diagnosed
   as "wp-content/uploads/a client-type-cache/ isn't writable by the web server" (task 869ehwpq4)
   and, separately, as a crash-guard problem (task 869ehwpnu) — both real, both shipped, neither
   was the actual root cause, because the guard code they fixed was inside a function
   (`bi_cached_image_preview_rel()`) that was itself unreachable: it only runs once
   `file_exists($local_abs)` is true, and nothing ever made that true.
3. **Diagnostic test:** before accepting "it's a permissions/environment issue" for a cache that
   "never seems to populate," grep the codebase for every write to that exact directory/path
   prefix. Zero writers anywhere (not "zero writers on this environment") reclassifies the bug
   from infra to missing-implementation — a fundamentally different, agent-doable fix.
4. **The fix is often already in the codebase, under a different function name.** A working sibling
   pipeline for the same *class* of problem (download once, cache, serve locally, protect against
   oversized sources) had already been built for a different set of call sites
   (`bi_remote_image_async()`, `uploads/bi-remote/`). Redirecting the phantom-cache function to
   delegate to the working sibling — rather than writing a second, parallel downloader — is both
   less code and a single choke-point fix: every call site of the phantom function (23 call sites
   across 9 templates here) is covered automatically, with zero template changes.

## Key Concepts

- **Phantom cache** — a cache-check with no writer anywhere in the codebase; distinct from a
  *broken* cache (has a writer, but it fails on some environments) or a *cold* cache (has a
  writer, just hasn't run yet).
- **Missing-writer vs. environment-specific** — the distinguishing grep: search for every
  call site that could plausibly write into the target path/prefix. If there are zero across
  the entire history of the file (`git log -p -- <dir>` or a simple text search for the
  directory string as a write target), it was never wired up on ANY environment, not just this
  one — ruling out permissions/deploy-specific tasks as the actual root cause.
- **Second-downloader duplication** — the natural (wrong) instinct once a phantom cache is found
  is to implement the missing writer from scratch. Check first whether a working analog already
  exists for a sibling use case in the same codebase; reusing it is both DRY and a single
  choke-point fix.

## Architecture / Mechanism

a client Insights theme (`functions.php`) had two remote-image caching pipelines coexisting:

- `bi_remote_image_async()` / `bi_remote_paths()` / `bi_build_remote_webp()` /
  `bi_write_webp_variant()` — genuinely working: non-blocking, WP-Cron-driven, writes resized
  WebP variants to `uploads/bi-remote/`, guards oversized sources via a 40MP decode-pixel limit.
- `bi_local_cached_remote_image()` — the phantom: computed a path under
  `uploads/a client-type-cache/`, checked `file_exists()`, and returned the original URL
  unconditionally on a miss. No code path anywhere ever downloaded a file into
  `a client-type-cache/` — the "download" step this function's own logic assumed as a precondition
  simply didn't exist.

Fix: rewrote `bi_local_cached_remote_image()` to delegate directly to `bi_remote_image_async()`
(same non-blocking semantics: serve original + queue on miss, serve cached WebP on hit). The
`a client-type-cache/` directory and its dedicated writer (`bi_cached_image_preview_rel()`) were
left untouched — it turned out to have one other, legitimate, unrelated caller
(`bi_maybe_preview_local_upload_url()`, for previewing *already-locally-uploaded* files, which
genuinely do exist on disk) — so removing it entirely would have broken a real, separate feature.

## Implications for Jengo

- When a task frames a "cache never populates" symptom as a permissions/environment problem,
  don't take that framing at face value — grep for the writer first. If it's structurally
  missing (not environment-specific), the two prior "fix the permissions"-shaped tasks were
  solving a real but secondary problem; the primary fix is a missing-writer implementation,
  not an ops fix.
- Before writing a new downloader/cache-writer, search the same codebase for a working sibling
  pipeline serving a similar class of asset. A "second downloader" is scope creep and a
  maintenance liability even when it works correctly.
- When redirecting a phantom-cache function to a sibling pipeline, verify EVERY OTHER caller of
  any shared helper function first (here: `bi_cached_image_preview_rel()`) — a helper can look
  single-purpose but have a second, legitimate, unrelated caller that must be left alone.

## Connections to Existing Knowledge

- Verification technique used to prove the fix without a live WordPress/network stack extends
  [[headless-verify-gd-image-pipeline-via-cli-extension-flag-plus-eval-extraction]] (task
  869ehpfc5) from a single extracted function to a full extracted call-chain (7 interdependent
  functions), exercised across three simulated phases (cache-miss view → cron worker run →
  cache-hit view) against real GD-generated fixture images, including a 48MP fixture to prove the
  existing oversized-decode guard protects the new path too.
- Related misdiagnosis-by-plausible-alternative-explanation pattern: see
  [[stale-comment-claiming-shared-content-locates-missing-wiring]] — same family of bug (a
  plausible-looking piece of infrastructure that references/reuses something that doesn't
  actually exist yet), different specific shape (comment vs. cache-check).

## Actionable Takeaways

- Add "grep for the writer, not just the reader" as a standard first move whenever a task
  describes a cache/queue/pipeline that "isn't populating" or "seems empty" — before accepting
  a permissions/environment/deploy framing.
- When fixing a phantom cache, check for and reuse an existing working sibling pipeline before
  building a new writer from scratch — it is very often already present for a related asset
  class in the same file.
