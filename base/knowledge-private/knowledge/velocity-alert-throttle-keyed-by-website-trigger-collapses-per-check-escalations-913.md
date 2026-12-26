---
title: Shared (website, trigger) alert throttle silently collapses distinct per-check escalations reused onto it
source: task 913 / PR #755 review, seo-god (Regression Escalation feature)
type: pattern
date_integrated: 2026-08-29
tags: [code-review, notification-infra, throttle, shared-infra-reuse, seo-god, velocity-alert]
relevance_to_jengo: recurring review-time finding class — a generic per-(website, category) rate limiter reused for a new per-entity concern silently drops legitimate distinct alerts, with no test surfacing it because tests mock the alert-service call, never the real throttle
---

# Shared (website, trigger) alert throttle silently collapses distinct per-check escalations

## Core Claims

1. seo-god's `VelocityAlertService`/`InMemoryVelocityAlertThrottle` (Step 16 infra,
   see [[seo-god-velocity-alert-service-shipped-unwired-298]]) throttles alerts keyed
   only by `(int WebsiteId, VelocityTrigger Trigger)` — a `ConcurrentDictionary` with
   no third dimension. This was correct for its original 5 triggers
   (SprintCapReached, CooldownAbuse, LowIndexation, DriftBlocked, PhaseRegression):
   each is a whole-website state that can only be true once at a time (one current
   phase, one current sprint-cap fraction), so "one alert per website per trigger per
   6h" never drops a *distinct* concern.
2. Task 913 (PR #755) added a 6th trigger, `ChronicRegression`, reusing the exact same
   throttled pipeline to escalate a technical-audit check that reappeared shortly
   after being confirmed fixed. But `ChronicRegression` is fundamentally
   **per-check**, not per-website — a single website can have several independent
   audit categories (Performance, Security, Mobile, Indexing, StructuredData, Links,
   Images, AiCrawlers) each with their own regression history.
3. `FixVerificationService.DetectRegressionsAsync` loops over every regressed
   `AuditIssue` in one completed audit run and calls
   `RaiseChronicRegressionAsync` once per issue — all sharing the same
   `(websiteId, ChronicRegression)` throttle key. If two or more DISTINCT checks
   independently qualify for escalation in the same run (or within the same 6h
   `ThrottleHours` window), only the FIRST one's alert is actually dispatched to
   Slack/email; the rest return `false` from `RaiseAsync` silently (a debug/info log
   line, no exception, no test failure) — the owner never sees them.
4. This is invisible to the PR's own test suite because every
   `FixVerificationServiceTests` case mocks `IVelocityAlertService` and asserts on
   the mocked call's arguments, never wiring the real `VelocityAlertService` +
   `InMemoryVelocityAlertThrottle` together — so a throttle-key collision across two
   different checks in one run is structurally untestable by the PR's own tests.

## Key Concepts

- **Per-website-state trigger vs. per-entity trigger.** A throttle/dedup key that
  fits a "there can only be one of these active at a time" trigger (a phase, a
  sprint-cap fraction) silently under-covers a NEW trigger reused onto the same
  infra whose real identity is finer-grained (a specific check/finding/entity).
- **Mocked-dependency tests prove the SERVICE call happened, not that the shared
  INFRA underneath it (throttle, dedup, rate limit) actually delivers for every
  concurrently-qualifying instance.** A test asserting `alertService.Verify(...)`
  only proves the call site is wired correctly — it says nothing about what a REAL
  `IVelocityAlertService` implementation's own internal throttle would do when
  called N times in a tight loop with the same (websiteId, trigger) pair.

## Architecture / Mechanism

```
FixVerificationService.DetectRegressionsAsync(run)
  foreach issue in currentIssues:            // multiple distinct checks can regress in ONE run
    if issue is a regression within window:
      await _alertService.RaiseChronicRegressionAsync(websiteId, ..., issue.Title, ...)
        -> VelocityAlertService.RaiseAsync(evt)
             -> _throttle.TryAcquire(evt.WebsiteId, evt.Trigger, now)   // KEY: (websiteId, trigger) ONLY
                  // 2nd+ call for the SAME website within ThrottleHours (default 6h)
                  // returns false — RaiseAsync returns false, no exception, no alert sent
```

## Implications for Jengo

When reviewing a PR that adds a new trigger/case to an EXISTING shared
throttle/dedup/rate-limit mechanism, don't just check that the new call site is
wired correctly — check whether the shared mechanism's KEY GRANULARITY still holds
for the new trigger's real identity. Ask: "could two distinct, independently-true
instances of this NEW trigger fire for the same outer key (website/tenant/whatever)
within one throttle window?" If yes, and nothing in the reused key distinguishes
them, the second (and any further) instance is silently dropped — a genuine,
in-scope CHANGES REQUESTED finding, not a hypothetical edge case, especially when
the PR's own multi-category audit domain (8 categories here) makes simultaneous
distinct regressions plausible, not rare.

Detect by reading the throttle/dedup implementation's actual key type directly
(`ConcurrentDictionary<(int, TriggerEnum), ...>` is unambiguous — no live test
needed to prove the collision, it's a pure key-arity fact) rather than trusting
the new trigger's own unit tests, which mock past the real collision surface by
construction.

## Connections to Existing Knowledge

- [[seo-god-velocity-alert-service-shipped-unwired-298]] — the sibling failure mode
  on the SAME infra: a shipped, well-tested alert service never gets CALLED at all.
  This finding is the opposite failure shape on the same file family: the call
  happens, but the shared throttle underneath silently swallows some of the calls
  once a new, finer-grained trigger is layered on.
- Matches the review protocol's "MULTI-SOURCE-GATE-REUSE-VS-SINGLE-SOURCE-WRITER"
  and "IDEMPOTENCY-GATE-KEYED-TO-RECORD-NOT-ACTION-SUCCESS" check families in
  `jengo-system-private` review instructions — same root shape (a generic
  mechanism built for one granularity silently mismatches a new, finer-grained
  consumer), different concrete mechanism (a throttle dictionary key, not a config
  write path or an idempotency flag).

## Actionable Takeaways

- Fix applied in review comment: give `IVelocityAlertThrottle.TryAcquire` an
  optional discriminator string (or a dedicated per-check throttle for
  `ChronicRegression` specifically), keyed by `checkTitle + pageUrl` in addition to
  `(websiteId, trigger)`, so distinct checks on the same website each get their own
  throttle slot.
- General rule for future reviews of "reuse the existing alerting/throttle/dedup
  pipeline for a new trigger" PRs: grep the shared mechanism's key type FIRST,
  before reading the new trigger's own tests — the tests will almost always look
  complete regardless of whether the key granularity is right.
