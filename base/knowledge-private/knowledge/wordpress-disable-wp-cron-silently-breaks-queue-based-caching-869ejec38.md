---
title: DISABLE_WP_CRON silently breaks any wp_schedule_single_event()-based queue
source: task 869ejec38 (a client Insights, a client-platform, PR #1106)
type: discovery
date_integrated: 2026-08-18
tags: [wordpress, wp-cron, caching, deploy-verification, dead-code, ftp-only-diagnosis]
relevance_to_jengo: recurring theme (headless-orchestration-no-browser-mcp knowledge cluster) is verifying a fix actually took effect live, not just that the code merged — this is a concrete new failure class in that cluster, specific to any WordPress site with DISABLE_WP_CRON set
---

# DISABLE_WP_CRON silently breaks any wp_schedule_single_event()-based queue

## Core Claims

1. A merged, code-correct PR can still leave a reported bug completely unfixed on a live WordPress site if the fix relies on `wp_schedule_single_event()` and the site has `DISABLE_WP_CRON=true` with no external system cron configured — the event queues in the DB, `wp_next_scheduled()` returns truthy, and nothing ever dequeues it. There is no error anywhere: no PHP warning, no failed-request log, nothing in `debug.log`. It just silently never runs.
2. The fix (a forced non-blocking loopback to `wp-cron.php`) has its own subtle failure mode: `wp-cron.php`'s own lock check (`$doing_cron_transient !== $doing_wp_cron`) requires the `doing_cron` transient to be SET to the exact same key the request's `?doing_wp_cron=` query param carries, matching WP core's own `spawn_cron()`. A naive reimplementation that builds the request URL but skips `set_transient('doing_cron', $doing_wp_cron)` returns HTTP 200 with an empty body — indistinguishable from success — while silently processing nothing.
3. A refactor that swaps a caching function's storage backend (e.g. from one cache directory scheme to another) can silently orphan a helper function that used to be wired into the old code path. `bi_cached_image_preview_rel()` (an existing oversized-source → downscaled-preview guard) was called by the pre-refactor `bi_local_cached_remote_image()`; the refactor (PR #1095) rewrote the function to delegate to `bi_remote_image_async()` and dropped the call entirely — the helper stayed defined, `grep`-findable, syntactically fine, and completely unreachable. `php -l` and even `git show`-diff review both miss this class of bug; only "grep for every call site of every touched function, confirm none went to zero" catches it.

## Key Concepts

- **WP-Cron pseudo-cron**: WordPress's default cron implementation fires a non-blocking loopback HTTP request to `wp-cron.php` at the end of a normal page load (unless `DISABLE_WP_CRON` is true). Many hosts set `DISABLE_WP_CRON=true` and expect a REAL system cron job to hit `wp-cron.php` periodically instead — but nothing enforces that the host operator actually configured one.
- **`wp-cron.php`'s lock mechanism**: reads/writes a `doing_cron` transient keyed by a `sprintf('%.22F', microtime(true))` timestamp string, matched against the `?doing_wp_cron=` GET param. This exists to prevent overlapping cron runs, but it means any HAND-ROLLED trigger of `wp-cron.php` must replicate BOTH halves (set the transient, AND pass the same value as the query param) or the request silently no-ops.
- **`DISABLE_WP_CRON` does not gate `wp-cron.php` itself** — the constant only skips the AUTOMATIC trigger normally fired on page load. Hitting `wp-cron.php` directly (by an external system cron, or a hand-rolled loopback like this fix) always works regardless of the constant. This is documented in `wp-cron.php`'s own header comment but easy to miss.

## Architecture / Mechanism

Diagnosis path that worked (no SSH access to the WordPress host, FTP only):
1. Drop a throwaway diagnostic PHP script into the FTP web root that does `require __DIR__ . '/wp-load.php';` then calls real WP functions (`get_option`, `wp_next_scheduled`, etc.) — this is the established pattern (`bi-diag-*.php`, `bi-fatal-probe-*.php` already existed from prior sessions).
2. It revealed `DISABLE_WP_CRON: true` and a 108-item, weeks-old stuck queue (`bi_pending_remote`).
3. Directly `do_action()`-ing the worker closure in-process confirmed the WORKER logic itself was fine (20 items processed in ~51s, network-bound) — isolating the bug to the TRIGGER mechanism, not the caching logic.
4. First attempted fix (loopback without setting the lock transient) returned HTTP 200 but changed nothing — a silent no-op that would have looked like success without the queue-count check.
5. Corrected fix (set transient first, mirroring `spawn_cron()`) drained the queue via real page traffic within ~1 minute per 20-item batch.
6. Delete all throwaway diagnostic/test scripts from the web root before finishing — they're arbitrary-code-execution surface if left behind.

Separately, for Done-when item 2 (oversized-source downscale), since no real cached file happened to exceed the 1.2MB threshold, verification used a SYNTHETIC test: generate a large true-color JPEG with dense small-tile random-color rectangles (flat/large rectangles compress too well under JPEG to reliably exceed the threshold; small dense tiles maximize high-frequency content) via GD, place it at the exact cache path the hash function would compute, call the real function, confirm it returns a `-preview.jpg` URL, then delete the artifacts.

## Implications for Jengo

- When diagnosing "PR merged but the live symptom persists" on ANY WordPress site, check `DISABLE_WP_CRON` and the relevant `wp_pending_*`/queue option EARLY — before assuming the code fix is wrong. A code-correct fix and a completely-unfixed live symptom are not contradictory when a queue-based mechanism is involved.
- When re-wiring or reusing an existing helper function during a refactor, explicitly grep for its call sites BEFORE and AFTER the change and confirm the count didn't drop to zero — this is a distinct failure class from "did I break the function's logic" (which code review naturally catches) and from "does it compile" (`php -l`).
- A synthetic-artifact test (generate exactly the input shape needed, exercise the real function, delete the artifact) is a valid live-verification technique when the live dataset happens not to contain a case that exercises a given code path — don't skip verifying a Done-when item just because no real-world example currently triggers it.
- Always clean up throwaway diagnostic PHP scripts from a shared web root after using them — they're a real (if small) attack-surface increase if forgotten.

## Connections to Existing Knowledge

- [[headless-orchestration-no-browser-mcp-transient-playwright-install]] and the whole cluster of "verify without a browser" patterns in `jengo-system-private/CLAUDE.md` — this is the same discipline (prove the live symptom is actually resolved, not just that code merged) applied to a queue/cron timing bug rather than a UI/API contract bug.
- [[review-shared-test-server-stale-deploy-live-verify-false-negative-869egkd8q]] — same family of "don't trust a shared test server's current state without checking what it's actually running/doing", though that pattern is about stale deploys and this one is about a stale/stuck background queue on an up-to-date deploy.

## Actionable Takeaways

- Add "check DISABLE_WP_CRON + relevant pending-queue option counts" as an early diagnostic step for any WordPress task where a merged fix doesn't show live effect and the mechanism involves `wp_schedule_single_event()`.
- When hand-rolling a `wp-cron.php` trigger, always set the `doing_cron` transient before firing the request — never just build the URL.
- When refactoring a function that calls sibling helpers, diff call-site counts for every touched helper, not just review the new function's own logic.
