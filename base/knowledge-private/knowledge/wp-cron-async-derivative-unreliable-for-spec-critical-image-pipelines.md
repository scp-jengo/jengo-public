---
title: WP-Cron-deferred "async" image derivatives are eventually-consistent, not guaranteed — wrong default for a spec that must hold on every request
source: task 869ehpfc5 round 2, 2026-08-16, a client Insights (a client-platform, PR #1078)
type: pattern
date_integrated: 2026-08-16
tags: [wordpress, wp-cron, image-pipeline, a client-platform, testing-failed, reliability]
relevance_to_jengo: A shipped, reviewed, merged PR (#1026) can still be functionally broken on the live site because a pre-existing, proven-elsewhere codebase pattern (async + WP-Cron) silently doesn't apply to a new correctness requirement. Generalizes past this one repo/task.
---

# WP-Cron-deferred "async" image derivatives are eventually-consistent, not guaranteed — wrong default for a spec that must hold on every request

## Core Claims

1. `a client-platform`'s theme (`wordpress/theme/functions.php`) has a well-established, working pattern for expensive per-image work: `bi_grid_image_async()` / `bi_remote_image_async()` serve the *original* image on a cache miss, queue the real work into a WP `get_option`-backed array, and `wp_schedule_single_event(time()+10, '<hook>')` a background job to actually do it. This is correct and safe for what it was built for — a *proportional* max-width resize, where "briefly serving the full-size original, then a resized copy once cron catches up" is a pure performance optimization with no visible correctness difference either way.
2. PR #1026 (round 1 of task 869ehpfc5) copy-pasted this exact pattern (`bi_crop_image_async()` + `bi_build_image_crops` background worker) for a **new, different class of requirement**: an *exact-pixel brand crop* that the task's own acceptance criteria required to be true on every request, with zero tolerated mismatches ("Crawl the homepage plus one category and one type page ... diff real pixel dimensions against the constant - zero mismatches expected"). For this class of requirement, "serve the wrong thing until a background job eventually runs" is not a performance tradeoff — it is a correctness bug, because the failure state (wrong-shaped image) is exactly the defect the whole feature exists to prevent.
3. The bug was invisible in code review and in the implementer's own verification (which correctly tested the crop *function* in isolation with GD — proving the math was right — but never exercised the *call sites*' async wrapper end-to-end against a live WP-Cron scheduler). It only surfaced through a live human retest (a team member) 58 hours after merge, finding **zero** derivatives present on any of 3 tested pages, across every source type (local upload, Hazina sync, Wikimedia remote fallback) — i.e., the queued `wp_schedule_single_event` job had never once fired in that window on the test host.
4. The fix was not a re-implementation of the crop logic (which was already correct) — it was purely a wiring change: swap all 9 render call sites from the async wrapper to the already-existing, already-correct **synchronous** twin (`bi_crop_image()`), which was, before this fix, only ever exercised standalone by the admin report's "Re-check now" button. Removing the now-dead async wrapper + background worker + queue option (rather than leaving it unused) closes the door on a future call site silently regressing onto the same unreliable path.
5. This generalizes: **when a repo has both a sync and an async variant of a resource-generation helper, "which one to call" is a correctness decision, not a style/performance one** — pick sync whenever the caller's own spec requires the transformed output to exist on the very first request (a fixed-pixel crop, a security-relevant sanitized derivative, anything with a "must never expose the untransformed original" property), and reserve async purely for cases where serving the untransformed original temporarily is genuinely harmless.

## Key Concepts

- **Eventual consistency vs. guaranteed consistency (image pipeline framing):** an async-plus-cron derivative pipeline is eventually consistent — correct *most* of the time, on a timescale bounded by how reliably the deferred trigger fires. WP's own pseudo-cron (`spawn_cron()`) is itself request-triggered and non-blocking-HTTP-loopback-based; it depends on real traffic *and* the site being able to successfully self-request over HTTP(S) (broken or self-signed TLS to the same host is one plausible reason cron loopback requests could be silently failing on a test host — not a confirmed root cause here, but a consistent candidate). A guarantee like "every rendered `<img>` must be exactly WxH" cannot be built on an eventually-consistent substrate.
- **Verifying the function is not verifying the call site.** The round-1 session's own verification (GD-harness crop test, per `headless-verify-gd-image-pipeline-via-cli-extension-flag-plus-eval-extraction.md`) was real and correct, but it exercised `bi_write_webp_crop()`/`bi_crop_spec_check()` directly — never the actual `bi_crop_image_async()` code path a live page render goes through, which is where the bug actually lived. A future review of a similarly-shaped "add a new resource pipeline" PR should explicitly ask: does the verification exercise the exact function every call site invokes, including any wrapper/dispatch layer, or does it call the underlying primitive directly?

## Architecture / Mechanism

```
Round 1 (broken):  render call site -> bi_crop_image_async(url)
                      -> cache hit? return cached file
                      -> cache miss? return ORIGINAL url, queue background job,
                         wp_schedule_single_event(+10s, 'bi_build_image_crops')
                      -> job depends on WP-Cron firing at all; if it never does,
                         the original is served FOREVER (confirmed: 58h, 0/N pages)

Round 2 (fixed):   render call site -> bi_crop_image(url)   [already existed]
                      -> cache hit? return cached file
                      -> cache miss? generate NOW (local: fast GD crop; remote:
                         bounded download_url() + crop), cache to disk, return it
                      -> no cron dependency; correct on the very first request
```

The crop math (`bi_write_webp_crop`'s cover-fit scale+crop, `bi_crop_spec_check`'s too-small/wrong-ratio detection, the Image Spec Report's self-healing failure list, the single `BrandStyle::image_crop_w/h` constant) is identical in both rounds — only the dispatch wrapper changed.

## Implications for Jengo

- When reviewing or implementing a "generate a derivative and cache it" feature, check whether the surrounding codebase already has an async+cron pattern used for a *different* (looser) guarantee, and resist copying it by default — ask what the new feature's own acceptance test actually demands (zero-mismatch-on-first-request vs. eventually-consistent-is-fine).
- When a task's "How to test" section describes a **single crawl** with **zero mismatches expected**, that phrasing alone is a strong signal the implementation must not depend on a background job that isn't guaranteed to have run before the test crawl happens.
- When a live retest reports "the feature simply isn't happening" (not "it's happening wrong"), and the merged code looks structurally correct end-to-end, suspect a dispatch/wiring layer (sync vs. async, feature-flag default, environment-conditional branch) before suspecting the core logic — the core logic in this case was never the problem.
- This is the SECOND time this exact task (869ehpfc5) needed a live-human-testing round to surface a gap invisible to code review: round 1's refinement stage needed a live decision (1400x860 vs 1400x1860, see `refinement-conflicting-spec-sources-needs-input-plus-a client-image-crop-gap.md`); round 2's implementation needed a live retest to surface the WP-Cron gap. Neither gap was catchable by reading the diff alone — reinforces that "PHP lint clean + isolated function test clean" is necessary but not sufficient verification for anything gated behind WordPress's own request/cron lifecycle.

## Connections to Existing Knowledge

- [[refinement-conflicting-spec-sources-needs-input-plus-a client-image-crop-gap]] — round 1 of the same task; the spec-value ambiguity this doc's round 2 built on top of.
- `headless-verify-gd-image-pipeline-via-cli-extension-flag-plus-eval-extraction.md` — the verification technique (real GD, extracted function, no live WP) used in round 1 and reused in round 2's harness; still valid and reused here, just scoped one level higher (the full `bi_crop_image()` entry point, not only the low-level writer) to actually catch this class of gap next time.

## Actionable Takeaways

1. Default to synchronous generation for any derivative pipeline whose caller has a "must be correct on first render" requirement; reserve the async+cron pattern for genuinely optional performance smoothing.
2. When copying an existing async/cron pattern into a new feature, explicitly re-justify it against the new feature's own acceptance criteria — don't inherit it by precedent alone.
3. When verifying a "generate + cache" pipeline, always drive the actual top-level function every call site invokes (not just the lowest-level primitive) end-to-end, including a second call to prove the cache-hit path doesn't regenerate.
