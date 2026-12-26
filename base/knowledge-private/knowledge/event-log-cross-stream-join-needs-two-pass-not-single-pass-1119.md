---
title: Joining a proposal event to its later verdict across per-role jsonl streams needs a two-pass collect-then-join, not a single streaming pass
source: task 1119, jengo-agi IdentityExperienceDigestService
type: pattern
date_integrated: 2026-09-30
tags: [event-log, jsonl, jengo-agi, correctness, testing]
relevance_to_jengo: applies to any future code reading jengo-knowledge-private/events/*.jsonl that needs to correlate two related events by id (proposal/verdict, task_started/task_completed, etc.)
---

# Cross-stream event joins (proposal → verdict) need two full passes, not one streaming pass

## Core Claim

Building `IdentityExperienceDigestService.LoadRejectedExperiments` (task 1119), the first
implementation processed `events/*.jsonl` files one at a time, in a single pass, building up a
`proposalsById` lookup as it went and matching each `experiment_verdict` line against whatever
proposals had been seen SO FAR. This is wrong whenever a proposal and its verdict live in
DIFFERENT stream files (e.g. a proposal logged under `session.jsonl`, its verdict later logged
under `deploy.jsonl` or `guardian.jsonl`) — `Directory.GetFiles(...).OrderBy(f => f, ...)`
(alphabetical by filename) gives no guarantee the proposal's file sorts before the verdict's
file, so a verdict can be processed before its own proposal has been indexed, silently losing
the join (the `Target`/`ExpectedEffect` fields came back `null` in a test that deliberately put
both events in the same file — the bug was reproducible even in the simple case, because the
single-pass code discarded fields it should have carried through).

## Key Concepts

- **A single sorted-by-filename pass over multiple independent append-only logs does not
  preserve any meaningful chronological or causal order across files.** Only ORDER WITHIN one
  file is guaranteed (append-only, never rewritten). Two events that are causally related (a
  proposal and its later verdict) can end up in different files by design (per-role streams
  exist specifically so parallel agents don't contend on one file) — nothing in the schema
  promises they'll be visitable in causal order across files in one linear scan.
- **The fix is the same shape `ExperimentGateService.LoadEvents` already uses**: do ONE full
  pass collecting every candidate event (all proposals, all verdicts) into separate
  dictionaries/lists FIRST, then do the correlation/join as a SEPARATE second step once
  everything is known. `ExperimentGateService` itself dodges this exact bug by returning
  `Proposals` and `Verdicts` as two flat lists and letting its OWN caller
  (`RenderRejectedExperiments`) do the join afterward — this task's new service needed to do
  the same two-phase shape internally, since its own return type needed the joined result, not
  two separate lists.
- **A test with both events in the SAME seeded file can still catch this** — the bug isn't
  about needing a multi-file fixture; a single-pass implementation that indexes proposals into a
  dictionary and looks them up while processing verdicts is ALSO wrong if it discards fields
  (like `Target`) instead of copying them into the final joined record. The two-pass fix solves
  both the cross-file-ordering risk and the field-loss bug in one restructuring.

## Implications for Jengo

Before writing ANY code that correlates two DIFFERENT event types by a shared id across
`events/*.jsonl` (proposal↔verdict is the only pair that exists today, but `task_started`/
`task_completed`, or a future `deploy`/`deploy_verified` pair, would have the identical shape):
default to a two-pass design — collect everything into per-type lookups first, join second.
Never assume a single sorted-by-filename streaming pass preserves causal order across files.

## Connections to Existing Knowledge

- The existing `ExperimentGateService.LoadEvents`/`RenderRejectedExperiments` split is the
  reference implementation of this pattern — read it before writing a NEW cross-stream join
  rather than re-deriving the two-pass shape from scratch.

## Actionable Takeaways

- Any future event-log correlation code (a task/PR lifecycle view, a deploy-outcome tracker,
  etc.) should collect all events into per-type dictionaries in one pass, then join in a
  second, separate step — never try to join while still streaming.
- Write at least one test where the two correlated events are seeded in the SAME file with the
  verdict listed textually after its proposal, to catch field-loss bugs independent of the
  cross-file-ordering risk (both bugs can hide behind a passing "happy path in one file" test if
  the join step blindly trusts whatever partial data it captured during the single pass).
