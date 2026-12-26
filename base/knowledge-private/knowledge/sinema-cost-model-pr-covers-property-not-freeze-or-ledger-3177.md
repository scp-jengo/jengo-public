---
title: Sinema PR #45 (task 3177) — cost-per-unit property added, freeze-at-enqueue and SFX ledger both skipped
source: task 3177 (JengoWork board 27), 2026-09-14
type: discovery
date_integrated: 2026-09-14
tags: [sinema, review, cost-model, spend-gate, code-review-pattern]
relevance_to_jengo: generalizes a review check for any "cost model prerequisite" PR that names 3 deliverables and ships 1
---

# A "cost model for the spend gate" PR that only adds the price property

## Core Claims

1. Task 3177 named three explicit deliverables in one sentence: (a) a cost-per-unit property on
   `ITtsGenerator`/`ISfxGenerator`/`IMusicGenerator`, (b) `TotalCostUsd` on "de bijbehorende
   ledgers" (plural — one per audio type), (c) the same freeze-at-enqueue pattern
   `VideoJobItem.CostUsd` already has. PR #45 (commit `ab3423b`) shipped only (a), plus a partial,
   wrongly-ordered version of (b) for TTS alone.
2. **Freeze-at-enqueue means computed-before-the-paid-call, stored on the job item.** Sinema's own
   established pattern (`VideoGenerationService.cs`): `ShotClipState.CostUsd` is computed from
   `RequestedSeconds`/`BilledSeconds` * `CostPerSecondUsd` during batch estimation, stored on
   `VideoJobItem.CostUsd`, and that SAME frozen value feeds the approval record, the budget check
   (`VideoOps.CheckBudget`), and the ledger entry — all BEFORE the provider is contacted. PR #45's
   `TtsService.cs` computes `CostUsd` inline at the `TtsUsageEntry` construction site, which sits
   AFTER `await _tts.GenerateAsync(...)` already ran (i.e., after the money is spent) — and never
   adds a `CostUsd` field to `AudioJobItem` at all. There is nothing on the job item a future
   budget check could read before dispatching the call.
3. **A newly-added interface property with zero read sites is a strong tell that the ledger/gate
   half was never wired**, not just deferred. `ISfxGenerator.CostPerSecondUsd` and
   `IMusicGenerator.CostPerSecondUsd` are declared and return 0 on the stub, but a repo-wide grep
   found no other reference anywhere. `PipelineService.EnsureSceneSfxAsync` calls
   `_sfx.GenerateAsync` with the cue's `duration` already known one line earlier — cost is
   trivially computable before the call — but nothing computes or records it, and no
   `SfxUsageLedger` model exists at all (unlike `TtsUsageLedger`/`VideoUsageLedger`/
   `ImageUsageLedger`, all pre-existing siblings in the same file).
4. `IMusicGenerator` has no real call site yet (`Program.cs` registers only the stub; nothing
   calls `GenerateAsync`) — its missing ledger is a genuinely smaller, non-blocking gap, since
   there is nothing live to under-track. Distinguishing "unwired because unused" from "unwired
   despite being called in production" (SFX's case) is the key severity split in this review.
5. The task also named a decision explicitly flagged "not to be deferred" (shared video budget
   pot vs. a separate audio cap) — the diff doesn't touch budget config at all, and the PR
   description/commit message never mentions it either. The implementer's own commit message was
   honest about scope ("Extend TtsUsageLedger... TtsService call site stamps CostUsd") — it never
   claimed SFX/Music ledgers or the freeze pattern, so this was a knowing partial delivery, not a
   masked one.

## Generalized review check

When a task names N concrete deliverables in one "Werk:"/"Definition of Done" sentence and cites
an EXISTING sibling feature as the pattern to mirror (here: `VideoJobItem.CostUsd`), don't stop at
confirming the new interface member compiles and is referenced somewhere — for each named
deliverable independently: (1) grep every consumer of a newly-added cost/rate property — zero
hits means it's decorative; (2) for a "freeze" requirement specifically, find the ORDER of
operations relative to the paid call (before vs. after) by reading the call site, not just
confirming a cost field exists somewhere in the diff; (3) check whether a plural noun in the task
text ("de bijbehorende ledgers") maps to one ledger model per named surface, and grep for each by
name. This is a concrete instantiation of the STATE-ENABLING CHECK / MODULAR-CHECKER-SHARED-FIELD-
UNCONSUMED CHECK family in the review-dispatch prompt, worth keeping as its own example because
the "property added, zero consumers, looks complete" shape recurs any time a task adds symmetric
interface members across several implementers but only wires ONE of them into a real call site.

## Connections
- [[review-modular-checker-shared-field-unconsumed-869cf620x]] — same "computed field, zero
  readers" shape, different domain (SEO audit checkers vs. cost interfaces).
- [[review-dual-system-settings-toggle-orphaned-869cf621d]] — same proportionality judgment
  (orphaned toggle with a live default vs. one that's genuinely reachable and broken).
- `sinema-branch-reconciliation-3395-wrong-head-pr-masks-real-fix.md`,
  `sinema-3178-stale-score-fields-plus-3151-tracker-drift-confirmed.md` — other Sinema
  review-session findings on this same board.

## Actionable Takeaways
- Task 3177 sent back to `todo` with a CHANGES REQUESTED comment naming all three gaps
  (freeze-at-enqueue, SFX ledger, the deferred budget-pot decision) plus file:line references.
- Whoever picks this up next should add `CostUsd` to `AudioJobItem` (computed before
  `_tts.GenerateAsync`), add a `SfxUsageLedger`/`SfxUsageEntry` pair wired into
  `EnsureSceneSfxAsync` before the `_sfx.GenerateAsync` call, and answer the budget-pot question
  explicitly (even a one-line decision plus a follow-up task for the actual gate wiring is enough
  to close this task — the task doesn't require the gate itself, task 3154 does).
