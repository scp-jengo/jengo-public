---
title: SEO God velocity guard — a shared per-post rule silently under-enforces multi-post batches unless it compares against ProposedBatchSize
task: 786 (board 5, seo-god)
pr: https://github.com/owner/seo-god/pull/847
date: 2026-09-05
---

## Pattern

`SEOGod.Services.Velocity.Rules.SprintCapRule` (and, by the same shape,
any `IVelocityRule` implementation) is shared across every guarded publish
path via `VelocityContext.ProposedBatchSize` — single-post callers pass 1,
batch callers (`WordPressSyncController.BulkPublishPosts`,
`SprintService.ShipBatchAsync`) pass the real batch size. Before task 786,
`SprintCapRule` only failed when `remaining <= 0` (the cap was *already*
fully consumed) — it never checked whether the *proposed batch* would push
past the cap. For a single-post caller this is invisible (`remaining < 1`
is equivalent to `remaining <= 0`), so the gap only manifests for batch
callers with `ProposedBatchSize > 1`, and only when `0 < remaining <
ProposedBatchSize` (cap not yet reached, but this batch would blow past
it) — a narrow, easy-to-miss window.

`SprintService.ShipBatchAsync` had its own separate inline
`BATCH_EXCEEDS_CAPACITY` check that covered exactly this window — which is
exactly why nobody had noticed the shared rule's gap: the inline check was
masking it for the one caller that exercised large multi-post batches.
Folding `ShipBatchAsync` onto the shared guard (this task's actual goal)
meant the masking check disappeared, so the shared rule had to actually be
correct for both single- and multi-post callers.

## Fix

Changed the condition from `remaining <= 0` to `remaining <
ctx.ProposedBatchSize`. This is a strict generalization — mathematically
identical for `ProposedBatchSize == 1` (`remaining < 1` ≡ `remaining <=
0`), and additionally catches the "would exceed" case for
`ProposedBatchSize > 1`. No caller-side change needed; the fix is entirely
in the rule.

## Reusable insight

When a "shared" rule/check is fed a `proposedBatchSize`/`proposedCount`
parameter but its pass/fail condition only ever compares against a fixed
threshold (`<= 0`, `== max`, etc.) instead of against that parameter, the
rule is *only actually validated* by whichever caller happens to pass
`1`. A second caller that starts passing a real batch size later can
silently under-enforce — and if that caller previously had its own inline
check duplicating the same policy, removing the inline check (the natural
DRY move once a shared guard exists) is exactly the moment the shared
rule's gap becomes live. Before deleting an inline check in favor of a
shared one, re-derive the inline check's exact boundary condition and
confirm the shared rule reproduces it for every value of the batch-size
parameter, not just 1.

## Where this could recur

Every other `IVelocityRule` that reads `VelocityOptions` thresholds
(`BatchSizeRule` already compares directly against `ProposedBatchSize`,
so it was fine) should be re-audited the same way before any new batch
caller is wired onto `IVelocityGuardService.EvaluateAsync` with
`proposedBatchSize > 1`. See also [[seo-god-directorycitation-catalog-adapter-is-the-template-for-presence-checkers]]
for the general "shared adapter, re-verify all call sites" pattern in this
repo.
