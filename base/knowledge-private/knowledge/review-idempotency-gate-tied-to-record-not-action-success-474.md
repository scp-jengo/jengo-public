---
title: Idempotency gate keyed to record-existence, not action-success, silently drops the follow-on action on transient failure
source: JengoWork task 474 review (jengo-agi PR #97)
type: pattern
date_integrated: 2026-08-19
tags: [code-review, idempotency, dedup, reliability, jengo-agi]
relevance_to_jengo: jengo-agi is Jengo's own dispatch/reporting substrate — this pattern directly affects whether Jengo's own automated findings/tasks reliably surface to a human.
---

# Idempotency gate keyed to record-existence, not action-success

## Core Claim

A dedup/idempotency mechanism protecting a one-shot downstream side effect (create exactly
one task/notification/webhook per new item) can be internally consistent, well-tested, and
still silently drop the very action it exists to guarantee — because it marks an item "already
handled" the moment the item itself is *recorded* as known, rather than the moment the
downstream action actually *succeeds* for it.

## The Trap

Two gate designs look interchangeable but are not:

1. **Keyed to action success** — a nullable field (`TaskId`, `GapTaskId`) set ONLY when the
   downstream call succeeds. Absence of the field keeps the item eligible for a retry on the
   next cycle. Self-healing: a transient failure just means "try again next time."
2. **Keyed to record existence** — an item is "known" the instant it is merged/appended into a
   persisted array or file, independent of whether the downstream call for it ever ran or
   succeeded. A transient failure (rate limit, network blip, malformed response) permanently
   and silently drops the action — no retry path, no error surfaced to a human, and no way to
   later distinguish "nothing new was found" from "something new was found but never reported."

Design #2 passes every test that exercises the happy path (call succeeds → item recorded →
gate set), because the test never needs the downstream call to fail. The double-reporting
guard (never re-processing an already-known item) is usually correct and well-tested — the gap
is invisible unless you specifically ask "what happens to this item if the downstream call
fails on the FIRST attempt it's eligible for?"

## Detection

Grep the codebase for a SIBLING idempotency mechanism solving the same shape of problem. If one
exists using pattern #1 (on-success-only field), the new code should follow it. If the new gate
instead uses pattern #2, that's a real, in-scope finding — not a hypothetical edge case —
whenever the downstream call has any real failure mode (external API, network, parsing).

## Confirmed Instance

Task 474 / PR #97 (jengo-agi, periodic security-scan worker,
`Services/SecurityScanService.cs`): `ScanProjectAsync` uses array position
(`after.Findings.Skip(before.Findings.Count)`) to identify genuinely new findings — correct and
well-tested for never re-reporting an existing finding. But the moment a new finding is
appended to the tail and the file is saved back to disk, it becomes part of `before` on the
NEXT scan regardless of whether `_taskIntake.CreateTaskAsync` actually succeeded for it.
Nothing anywhere re-scans persisted findings for a null `TaskId` to retry — a transient ClickUp
API failure (rate limit, network error, unparseable response — all real, already-observed
failure modes of `TaskIntakeService.CreateTaskAsync` in this same codebase) permanently
suppresses that finding from ever generating a task.

The same codebase already has the correct pattern one file over:
`VersionTrackingService.EnsureGapTaskAsync` guards on
`string.IsNullOrWhiteSpace(project.VersionGapTaskId)` — the field is set only on success, so a
failed `CreateTaskAsync` call leaves it null and the very next scheduled check retries
automatically. The PR's own technical notes explicitly cited this exact method ("an idempotency
field on MonitoredProject like VersionGapTaskId") as the pattern to mirror — but the
array-membership design that was actually built doesn't have the retry property that makes the
cited pattern safe.

## Implications for Jengo

- When reviewing (or writing) any new "report this finding/event exactly once" mechanism,
  explicitly trace what happens on a first-attempt failure — not just what happens on success
  and what happens on a repeat.
- jengo-agi has an established, correct idiom for this (`VersionGapTaskId`-style nullable
  fields set only on success). New reporting mechanisms in this codebase should be checked
  against that idiom specifically, since it's the local precedent a reviewer/implementer would
  otherwise have to rediscover from scratch.
- This is now also encoded as a numbered review check ("fiftieth branch") directly in
  `Services/AgentCoordinator.cs`'s `BuildReviewTaskPrompt`, so future automated review dispatch
  sessions carry this check without needing to rediscover it.

## Connections to Existing Knowledge

- `knowledge/review-sync-route-sets-but-never-clears-869ehd33y.md` — a related but distinct
  one-way-sync gap (a field that can only grow toward a value, never shrink toward absence).
  Both are "the gate doesn't cover the full state-transition space" bugs, but this one is about
  retry-on-failure, not clear-on-empty.
- `knowledge/review-fail-open-default-reopens-same-day-safety-fix-869edvxrr.md` — another
  gate-design class of bug in the same review vocabulary (a default that silently grants what
  should require an explicit opt-in).
- `jengowork-task474-jengoagi-security-worker-refined.md` (project memory) — the task this
  pattern was found on.

## Actionable Takeaways

- When building a new idempotency gate for a "report once" mechanism, default to pattern #1
  (key on downstream success), not pattern #2 (key on record existence), unless there's a
  specific reason the two need to diverge.
- When reviewing one, always ask explicitly: "if the downstream call fails on the very first
  attempt, does this item ever get another chance?"
