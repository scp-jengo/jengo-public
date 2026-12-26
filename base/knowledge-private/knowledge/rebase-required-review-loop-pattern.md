---
title: Rebase-required review loop — a distinct failure mode from stale-commit review loops
source: ClickUp task 869cp02ht watchdog session 2026-05-14
type: pattern
date_integrated: 2026-05-14
tags: [watchdog, review-loop, pr-rebase, agent-coordinator, base-drift]
relevance_to_jengo: Refines the watchdog protocol's Step 2C — which currently only catches one of two structurally different review-loop patterns
---

# Rebase-required review loop

## The pattern

Watchdog Step 2C currently defines a "review loop" as:

> reviewer keeps rejecting the same fixed code → reviewer was looking at a stale commit → next review agent will recheck HEAD SHA → move to `review` so it retries.

This catches **the reviewer-bug variant** of a review loop. There is a second, structurally different variant:

> reviewer keeps rejecting the same code → reviewer is **correct** — PR has unresolved rebase conflicts against the (advancing) base branch → no amount of re-review fixes it → the TODO agent must rebase, not the review agent recheck.

These two share a surface signature ("same commit reviewed 3×, CHANGES REQUESTED each time") but require opposite actions:
- Reviewer-bug variant → kick task back to `review` for re-check.
- Rebase-required variant → kick task back to `todo` for the implementer to rebase, with explicit conflict-resolution guidance.

## How to distinguish them

Check `gh pr view <n> --json mergeable,mergeStateStatus`:
- `mergeable: MERGEABLE` + reviewer says rejected → **reviewer-bug variant**. Apply Step 2C as written.
- `mergeable: CONFLICTING` / `mergeStateStatus: DIRTY` → **rebase-required variant**. Reviewer is correct. Task must go back to TODO with rebase plan.

## Why the loop persists in the rebase-required variant

Three reinforcing causes seen in 869cp02ht:

1. **TODO agent prompt doesn't differentiate "first implementation" from "fix existing PR".** When a TODO agent picks up a task that already has a PR, it should first check that PR's mergeable status before writing new code. If `CONFLICTING`, the work IS the rebase, not new commits.

2. **Long review cycles ⇒ base drift.** PR #18 was open ~2 weeks. In that time, `feature/context-detection-service` advanced 5 commits, including a `vitest 2.x → 3.x` upgrade. The PR's pinned `vitest@^2.1.8` became semantically incompatible with base — a hand-merge of `package.json` is required (use base's `vitest@^3.0.0` but bump `@vitest/coverage-v8` to match). This is the kind of merge that an auto-resolver gets wrong because the right answer is "take some-of-each + bump a version pin."

3. **Monthly usage limits manufacture false counter inflation.** Of the 5 processed runs on 869cp02ht, 3 hit `You've hit your org's monthly usage limit` — pure no-ops that incremented the loop counter without trying. The orchestrator's loop-detection is run-count-based, not work-count-based, so usage-cap-bounce inflates the loop signal. Watchdog needs to audit logs for usage-cap no-ops before treating a loop as real.

## What this means for the watchdog protocol

A future iteration of Step 2C should add a sub-step:

```
2C(a) — REVIEW LOOP: stale-commit variant
   IF mergeable: MERGEABLE → reviewer was looking at stale HEAD
   → post HEAD SHA confirmation comment, move task → review

2C(b) — REVIEW LOOP: rebase-required variant
   IF mergeable: CONFLICTING → reviewer is correct
   → post consolidated rebase plan with explicit per-file conflict resolution
   → move task → todo (or keep at todo if already)
   → if base-drift introduced a version bump, name the bump explicitly so the
     TODO agent doesn't downgrade-and-reintroduce-the-conflict next iteration.
```

## What this means for the TODO agent prompt

`BuildTodoTaskPrompt` in `AgentCoordinator.cs` should, when a PR already exists for the task:
1. Fetch PR mergeable status before opening any editor.
2. If `CONFLICTING`, the FIRST action is rebase, not feature work.
3. If review comments contain explicit conflict-resolution tables, follow them rather than re-deriving the merge.

## Cross-connections

- [[ai-direction-ordinary-voice-why]] — corporate greed / institutional deugniet pattern: "the system rewards counting attempts, not finishing tasks." Run-count-based loop detection vs work-count-based is a micro-instance.
- The Dr. Fox / fluency-vs-friction pattern ([[dr-fox-peterson-academy-illusion-of-learning]]) applies: review comments that *look* like they describe the same problem each time can mask a structural shift (stale-commit vs. rebase-conflict). The reviewer being right 3× in a row is not laziness; it's the system's loop-detector confusing identical-symptom for identical-cause.

## Confidence

Physicist 0.85 — single observation, but the structural distinction is logically clean and immediately actionable. The watchdog protocol update is a small edit; the agent prompt update is the bigger lift and requires testing.
